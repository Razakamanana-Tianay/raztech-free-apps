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

    def test_target_is_per_company_setting(self):
        low = self._order(self.cheap)
        settings = self.env['res.config.settings'].create({'rz_target_margin': 10.0})
        settings.execute()
        low.invalidate_recordset()
        self.assertFalse(low.rz_below_target)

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
