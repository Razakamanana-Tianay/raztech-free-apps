# © 2025 RazTech — License LGPL-3
from odoo import api, fields, models

PREMIUM_URL = 'https://apps.odoo.com/apps/modules/18.0/sale_profit_guardian'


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
            order.rz_below_target = has_lines and pct < order.company_id.rz_target_margin
