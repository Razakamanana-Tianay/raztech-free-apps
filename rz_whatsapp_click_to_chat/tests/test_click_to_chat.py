# © 2025 RazTech — License LGPL-3
from datetime import timedelta
from urllib.parse import parse_qs, urlparse

from odoo import fields
from odoo.exceptions import UserError
from odoo.tests import HttpCase, tagged
from odoo.tools.safe_eval import safe_eval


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

    def test_message_in_the_language_of_the_customer(self):
        self.env['res.lang']._activate_lang('fr_FR')
        self.env['ir.module.module'].search([('name', '=', 'rz_whatsapp_click_to_chat')])._update_translations(['fr_FR'])
        self.partner.lang = 'fr_FR'
        self.order.order_line.price_unit = 1234.5
        message = self._wizard(self.order).message
        self.assertIn('Voici votre devis', message)
        self.assertRegex(message, r'\d.?\d{3},\d\d', 'the amount is written the French way too')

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
        self.assertIn(f'your invoice {invoice.name}', self._wizard(invoice).message)
        self.assertIn(f'your order {self.order.name}', self._wizard(self.order).message)
        credit_note = invoice._reverse_moves()
        credit_note.action_post()
        self.assertIn(f'your credit note {credit_note.name}', self._wizard(credit_note).message)
        self.assertTrue(self._wizard(self.partner).message.startswith('Hello Sarah Collins'))

    def _invoice(self, due, partner=None, post=True):
        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice', 'partner_id': (partner or self.partner).id, 'invoice_date': due, 'invoice_date_due': due,
            'invoice_line_ids': [(0, 0, {'name': 'Oak table', 'quantity': 1, 'price_unit': 100, 'tax_ids': [(5,)]})]})
        if post:
            invoice.action_post()
        return invoice

    def _overdue(self):
        """What the menu shows, with the date rule the browser works out."""
        domain = safe_eval(self.env.ref('rz_whatsapp_click_to_chat.action_rz_wa_overdue').domain,
                           {'context_today': lambda: fields.Date.context_today(self.partner)})
        found = self.env['account.move'].search(domain)
        self.assertEqual(found, self.env['account.move'].search(self.env['account.move']._rz_wa_overdue_domain()))
        return found

    def test_overdue_invoices(self):
        today = fields.Date.context_today(self.partner)
        late, later = self._invoice(today - timedelta(days=40)), self._invoice(today - timedelta(days=5))
        due_today, draft = self._invoice(today), self._invoice(today - timedelta(days=9), post=False)
        other = self._invoice(today - timedelta(days=3), self.env['res.partner'].create({'name': 'Tom', 'phone': '+44 7700 900 456'}))
        found = self._overdue()
        self.assertTrue(late | later | other <= found)
        self.assertFalse((due_today | draft) & found)
        self.assertEqual((late.rz_wa_days_late, late.rz_wa_phone), (40, '+44 7700 900 123'))
        action = later.action_rz_wa_remind()
        wizard = self.env['rz.wa.click.wizard'].with_context(**action['context']).create({})
        self.assertTrue(wizard.message.startswith('Hello Sarah Collins'))
        for text in (late.name, later.name, 'access_token=', 'past their due date'):
            self.assertIn(text, wizard.message)
        self.assertNotIn(other.name, wizard.message)
        self.assertNotIn(due_today.name, wizard.message)
        wizard.action_open()
        self.assertEqual((late | later).mapped('rz_wa_reminded'), [today] * 2, 'both were in the message')
        self.assertFalse(other.rz_wa_reminded)
        alone = self.env['rz.wa.click.wizard'].with_context(**other.action_rz_wa_remind()['context']).create({})
        self.assertIn('was due on', alone.message)

    def test_paid_invoice_leaves_the_list(self):
        invoice = self._invoice(fields.Date.context_today(self.partner) - timedelta(days=9))
        self.env['account.payment.register'].with_context(active_model='account.move', active_ids=invoice.ids).create({})._create_payments()
        self.assertNotIn(invoice, self._overdue())

    def test_number_needs_country_code(self):
        wizard = self._wizard(self.order)
        wizard.phone = '1234'
        with self.assertRaises(UserError):
            wizard.action_open()

    def test_local_number_gets_its_country_code(self):
        self.env.company.country_id = self.env.ref('base.fr')
        for typed, country, expected in (
                ('034 12 345 67', 'base.mg', '261341234567'), ('06 12 34 56 78', 'base.fr', '33612345678'),
                ('06 12 34 56 78', False, '33612345678'),  # the country of the company
                ('00261 34 12 345 67', 'base.fr', '261341234567'), ('+261 34 12 345 67', 'base.fr', '261341234567')):
            with self.subTest(typed=typed, country=country):
                self.partner.write({'phone': typed, 'country_id': country and self.env.ref(country).id})
                wizard = self._wizard(self.order)
                self.assertTrue(wizard.phone.startswith('+' + expected[:2]) or typed.startswith('+'), 'the person sees who gets it')
                self.assertEqual(urlparse(wizard.action_open()['url']).path, f'/{expected}')

    def test_local_number_without_a_country_is_refused(self):
        self.env.company.country_id = False
        self.partner.write({'phone': '034 12 345 67', 'country_id': False})
        wizard = self._wizard(self.order)
        self.assertEqual(wizard.phone, '034 12 345 67')
        with self.assertRaisesRegex(UserError, 'country code'):
            wizard.action_open()
        wizard.phone = '+261 34 12 345 67'
        self.assertEqual(urlparse(wizard.action_open()['url']).path, '/261341234567')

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

    def test_overdue_list_in_browser(self):
        self._invoice(fields.Date.context_today(self.partner) - timedelta(days=12))
        action = self.env.ref('rz_whatsapp_click_to_chat.action_rz_wa_overdue')
        self.browser_js(
            f'/web#action={action.id}',
            """
            const t = setInterval(() => {
                const m = document.querySelector('.modal [name=message] textarea');
                if (m && m.value.includes('A friendly reminder')) { clearInterval(t); console.log('test successful'); return; }
                const row = [...document.querySelectorAll('.o_rz_wa_overdue .o_data_row')].find(r => r.textContent.includes('Sarah Collins'));
                if (row && !m) { row.querySelector('.o_rz_wa_remind').click(); }
            }, 500);
            setTimeout(() => console.error('overdue list or reminder missing'), 20000);
            """,
            login='admin',
        )

    def test_overdue_cards_on_a_phone(self):
        self._invoice(fields.Date.context_today(self.partner) - timedelta(days=12))
        action = self.env.ref('rz_whatsapp_click_to_chat.action_rz_wa_overdue')
        self.assertEqual([kind for _view, kind in action.views][:2], ['tree', 'kanban'])
        self.patch(type(self), 'browser_size', '390x844')  # 17 reads them on the class
        self.patch(type(self), 'touch_enabled', True)
        self.browser_js(
            f'/web#action={action.id}',
            """
            const t = setInterval(() => {
                const m = document.querySelector('.modal [name=message] textarea');
                if (m && m.value.includes('A friendly reminder')) { clearInterval(t); console.log('test successful'); return; }
                const card = [...document.querySelectorAll('.o_rz_wa_cards .o_kanban_record')].find(r => r.textContent.includes('Sarah Collins'));
                if (!card || m) { return; }
                const button = card.querySelector('.o_rz_wa_remind'), box = button.getBoundingClientRect();
                if (box.left < 0 || box.right > window.innerWidth) { clearInterval(t); console.error('the button is off the screen'); return; }
                button.click();
            }, 500);
            setTimeout(() => console.error('overdue cards or reminder missing'), 20000);
            """,
            login='admin',
        )
