# © 2025 RazTech — License LGPL-3
from odoo import api, fields, models

PREMIUM_URL = 'https://apps.odoo.com/apps/modules/19.0/sale_profit_guardian'


class ResCompany(models.Model):
    _inherit = 'res.company'

    rz_target_margin = fields.Float(string='Target Margin (%)', default=20.0,
                                    help='Quotations below this margin are shown in red.')


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    rz_target_margin = fields.Float(related='company_id.rz_target_margin', readonly=False)


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    rz_margin_pct = fields.Float(string='Margin %', compute='_compute_rz_margin', digits=(16, 1))
    rz_below_target = fields.Boolean(string='Below Target Margin', compute='_compute_rz_margin')
    rz_target_margin = fields.Float(related='company_id.rz_target_margin')
    rz_premium_url = fields.Char(compute='_compute_rz_margin')

    @api.depends_context('uid')
    @api.depends('margin', 'amount_untaxed', 'company_id.rz_target_margin', 'order_line')
    def _compute_rz_margin(self):
        # Margin Discount Approval can hide costs from some salespeople: this column follows it
        hidden = self.env.user.has_group('sale_profit_guardian.group_hide_costs')
        for order in self:
            order.rz_premium_url = PREMIUM_URL
            if hidden:
                order.rz_margin_pct = order.rz_below_target = False
                continue
            has_lines = bool(order.order_line.filtered(lambda l: not l.display_type))
            pct = (order.margin / order.amount_untaxed * 100) if order.amount_untaxed else 0.0
            order.rz_margin_pct = pct
            order.rz_below_target = has_lines and round(pct, 2) < order.company_id.rz_target_margin


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    rz_lowest_price = fields.Float(string='Lowest Price', compute='_compute_rz_lowest_price', digits='Product Price',
                                   help='The lowest unit price that still reaches your target margin, with the discount of the line.')
    rz_price_too_low = fields.Boolean(compute='_compute_rz_lowest_price')

    @api.depends_context('uid')
    @api.depends('purchase_price', 'price_unit', 'discount', 'product_uom_qty', 'price_subtotal', 'order_id.company_id.rz_target_margin')
    def _compute_rz_lowest_price(self):
        hidden = self.env.user.has_group('sale_profit_guardian.group_hide_costs')  # the cost could be worked out from it
        for line in self:
            line.rz_lowest_price = line.rz_price_too_low = False
            if hidden or line.display_type or line.is_downpayment or not line.product_id:
                continue
            keep, target = 1 - line.discount / 100, line.order_id.company_id.rz_target_margin / 100
            if line.purchase_price <= 0 or keep <= 0 or target >= 1:
                continue
            currency = line.currency_id or line.order_id.currency_id
            # the price may include taxes: only what is left of it counts for the margin
            taxes, price, net = line['tax_ids' if 'tax_ids' in line._fields else 'tax_id'], line.price_unit * keep or 100.0, 1
            if taxes:
                mode = {'document_tax_mode': line.document_tax_mode} if 'document_tax_mode' in line._fields else {}  # from Odoo 20
                net = taxes.compute_all(price, currency, 1000, product=line.product_id, partner=line.order_id.partner_id,
                                        **mode)['total_excluded'] / price / 1000
            lowest = line.purchase_price / (1 - target) / net / keep
            rounded = currency.round(lowest)
            if rounded < lowest - currency.rounding / 100:
                rounded = currency.round(rounded + currency.rounding)  # rounded down, it would miss the target
            line.rz_lowest_price = rounded
            line.rz_price_too_low = currency.compare_amounts(line.price_unit, rounded) < 0
