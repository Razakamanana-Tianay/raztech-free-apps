# © 2025 RazTech — License LGPL-3
from odoo.tests import HttpCase, tagged


@tagged('post_install', '-at_install')
class TestMarginInsights(HttpCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.company.rz_target_margin = 20.0
        cls.customer = cls.env['res.partner'].create({'name': 'Margin Customer'})
        cls.cheap = cls.env['product.product'].create({'name': 'Chair', 'list_price': 100, 'standard_price': 85})
        cls.rich = cls.env['product.product'].create({'name': 'Lamp', 'list_price': 100, 'standard_price': 50})

    def _order(self, product):
        return self.env['sale.order'].create({
            'partner_id': self.customer.id,
            'order_line': [(0, 0, {'product_id': product.id, 'product_uom_qty': 1})],
        })

    def test_below_and_above_target(self):
        low, good = self._order(self.cheap), self._order(self.rich)
        self.assertAlmostEqual(low.rz_margin_pct, 15.0, places=1)
        self.assertTrue(low.rz_below_target)
        self.assertFalse(good.rz_below_target)

    def test_notice_and_columns(self):
        low, good = self._order(self.cheap), self._order(self.rich)
        self.assertEqual((low.rz_margin_notice, good.rz_margin_notice), (True, False))
        arch = self.env['sale.order'].get_view(self.env.ref('sale.view_quotation_tree').id, 'list')['arch']
        shown = [name for name in ('rz_margin_pct', 'guard_margin_percent') if f'name="{name}"' in arch]
        self.assertEqual(len(shown), 1, 'one Margin % column, also next to Margin Discount Approval')
        if 'guard_rule_id' in low._fields:
            self.assertFalse(low.rz_premium_url)
            self.env['sale.margin.rule'].create({'name': '20 %', 'min_margin_percent': 20})
            low.invalidate_recordset()
            self.assertFalse(low.rz_margin_notice, 'the rule says it already')
            menus = self.env['ir.ui.menu'].load_menus(False)
            self.assertNotIn(self.env.ref('rz_sale_margin_insights.menu_rz_margin_analysis').id, menus)
        low.action_confirm()
        self.assertFalse(low.rz_margin_notice)

    def test_target_is_per_company_setting(self):
        low = self._order(self.cheap)
        settings = self.env['res.config.settings'].create({'rz_target_margin': 10.0})
        settings.execute()
        low.invalidate_recordset()
        self.assertFalse(low.rz_below_target)

    def test_lowest_price_reaches_the_target(self):
        order = self._order(self.cheap)
        line = order.order_line
        self.assertEqual((line.rz_lowest_price, line.rz_price_too_low), (106.25, True))
        line.price_unit = line.rz_lowest_price
        self.assertFalse(line.rz_price_too_low)
        self.assertGreaterEqual(round(order.rz_margin_pct, 6), 20)
        line.discount = 10
        self.assertEqual((line.rz_lowest_price, line.rz_price_too_low), (118.06, True))
        line.price_unit = 118.06
        self.assertGreaterEqual(round(order.rz_margin_pct, 6), 20)
        line.product_uom_qty = 0
        self.assertEqual(line.rz_lowest_price, 118.06)

    def test_lowest_price_with_tax_included(self):
        included = {'price_include_override': 'tax_included'} if 'price_include_override' in self.env['account.tax']._fields else {'price_include': True}
        tax = self.env['account.tax'].create(dict(included, name='VAT 20 incl', amount=20))
        self.cheap.taxes_id = tax
        line = self._order(self.cheap).order_line
        line.price_unit = 120
        self.assertAlmostEqual(line.rz_lowest_price, 127.5, 2)
        line.price_unit = line.rz_lowest_price
        self.assertGreaterEqual(round(line.order_id.rz_margin_pct, 2), 20)

    def test_no_lowest_price_without_a_cost(self):
        free = self.env['product.product'].create({'name': 'Advice', 'list_price': 50, 'type': 'service'})
        line = self._order(free).order_line
        self.assertEqual((line.rz_lowest_price, line.rz_price_too_low), (0, False))

    def test_empty_quotation_is_not_flagged(self):
        empty = self.env['sale.order'].create({'partner_id': self.customer.id})
        self.assertFalse(empty.rz_below_target)

    def test_free_app_never_blocks(self):
        low = self._order(self.cheap)
        low.action_confirm()
        self.assertEqual(low.state, 'sale')

    def test_banner_and_column_in_browser(self):
        low = self._order(self.cheap)
        self.browser_js(
            f'/web#model=sale.order&id={low.id}&view_type=form',
            """
            const t = setInterval(() => {
                const a = [...document.querySelectorAll('.alert-warning')].find(e => e.textContent.includes('below'));
                if (a && a.textContent.includes('15.0')) { clearInterval(t); console.log('test successful'); }
            }, 100);
            setTimeout(() => console.error('low-margin banner missing'), 12000);
            """,
            login='admin',
        )
