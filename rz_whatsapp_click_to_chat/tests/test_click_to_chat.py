# © 2025 RazTech — License LGPL-3
from urllib.parse import parse_qs, urlparse

from odoo.exceptions import UserError
from odoo.tests import HttpCase, tagged


@tagged('post_install', '-at_install')
class TestClickToChat(HttpCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env['res.partner'].create({'name': 'Sarah Collins', 'phone': '+44 7700 900 123'})
        product = cls.env['product.product'].create({'name': 'Oak table', 'list_price': 1290})
        cls.order = cls.env['sale.order'].create({
            'partner_id': cls.partner.id,
            'order_line': [(0, 0, {'product_id': product.id, 'product_uom_qty': 2})],
        })

    def _wizard(self, record):
        Wizard = self.env['rz.wa.click.wizard'].with_context(active_model=record._name, active_id=record.id)
        return Wizard.create({})

    def test_quotation_message_and_link(self):
        wizard = self._wizard(self.order)
        self.assertEqual(wizard.phone, '+44 7700 900 123')
        self.assertIn(self.order.name, wizard.message)
        self.assertIn('access_token=', wizard.message, 'the customer can open the quotation without an account')
        action = wizard.action_open()
        url = urlparse(action['url'])
        self.assertEqual((url.netloc, url.path), ('wa.me', '/447700900123'))
        self.assertIn(self.order.name, parse_qs(url.query)['text'][0])
        self.assertIn('WhatsApp chat opened with', self.order.message_ids[0].body)

    def test_invoice_and_contact(self):
        self.order.action_confirm()
        invoice = self.order._create_invoices()
        invoice.action_post()
        self.assertIn(invoice.name, self._wizard(invoice).message)
        self.assertTrue(self._wizard(self.partner).message.startswith('Hello Sarah Collins'))

    def test_number_needs_country_code(self):
        wizard = self._wizard(self.order)
        wizard.phone = '1234'
        with self.assertRaises(UserError):
            wizard.action_open()

    def test_button_on_quotation_in_browser(self):
        self.browser_js(
            f'/web#model=sale.order&id={self.order.id}&view_type=form',
            """
            const t = setInterval(() => {
                const b = [...document.querySelectorAll('.o_form_statusbar button, .o_statusbar_buttons button')]
                    .find(x => x.textContent.trim() === 'WhatsApp');
                if (b) { clearInterval(t); b.click(); }
            }, 100);
            const u = setInterval(() => {
                const m = document.querySelector('.modal textarea, .modal [name=message] textarea');
                if (m && m.value.includes('Hello Sarah Collins')) { clearInterval(u); console.log('test successful'); }
            }, 100);
            setTimeout(() => console.error('WhatsApp button or window missing'), 15000);
            """,
            login='admin',
        )
