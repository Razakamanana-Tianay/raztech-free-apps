# © 2025 RazTech — License LGPL-3
import base64
import io
from unittest import skipIf

from odoo.exceptions import UserError
from odoo.tests import HttpCase, tagged
from odoo.tools.binary import BinaryBytes

try:
    import pdfplumber  # noqa: F401
    from reportlab.pdfgen import canvas
except ImportError:
    canvas = None


def make_pdf(lines):
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    for i, line in enumerate(lines):
        c.drawString(40, 800 - 18 * i, line)
    c.save()
    return base64.b64encode(buf.getvalue()).decode()


@tagged('post_install', '-at_install')
@skipIf(canvas is None, 'pdfplumber and reportlab are needed')
class TestPdfBillStarter(HttpCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.company.name = 'My Shop Ltd'
        cls.supplier = cls.env['res.partner'].create({'name': 'Nordwood Supplies', 'is_company': True,
                                                      'vat': 'BE0477472701'})
        cls.bill = cls.env['account.move'].create({'move_type': 'in_invoice', 'invoice_date': '2026-11-02'})

    def _apply(self, lines, name='invoice.pdf'):
        wizard = self.env['rz.pdf.bill.wizard'].create({'move_id': self.bill.id, 'pdf': make_pdf(lines), 'pdf_name': name})
        return wizard.action_apply()

    def test_supplier_found_and_pdf_attached(self):
        self._apply(['Nordwood Supplies - Invoice 2041', 'Customer: My Shop Ltd', 'Oak table 2 1,290.00'], 'nw-2041.pdf')
        self.assertEqual(self.bill.partner_id, self.supplier, 'not our own company, also printed on the PDF')
        self.assertEqual(self.bill.message_main_attachment_id.name, 'nw-2041.pdf')
        self.assertFalse(self.bill.invoice_line_ids, 'lines are the premium app')

    def test_a_vendor_named_like_a_word_of_every_invoice(self):
        total, arts = self.env['res.partner'].create([
            {'name': 'Total', 'is_company': True, 'vat': 'FR40303265045'}, {'name': 'Arts', 'is_company': True}])
        with self.assertRaises(UserError):
            self._apply(['Somebody Else', 'Spare parts', 'Total 120.00'])
        self.assertFalse(self.bill.partner_id)
        self._apply(['Arts, Main Street 4', 'Total 120.00'])
        self.assertEqual(self.bill.partner_id, arts)
        self._apply(['Total', 'VAT FR40 303 265 045', 'Total 120.00'])
        self.assertEqual(self.bill.partner_id, total, 'its VAT number says it')

    def test_menu_creates_the_bill(self):
        wizard = self.env['rz.pdf.bill.wizard'].create({'pdf': make_pdf(['Nordwood Supplies', 'Invoice 7'])})
        action = wizard.action_apply()
        bill = self.env['account.move'].browse(action['res_id'])
        self.assertEqual((bill.move_type, bill.state, bill.partner_id), ('in_invoice', 'draft', self.supplier))
        self.assertTrue(bill.message_main_attachment_id)

    def _files(self, *files):
        return self.env['ir.attachment'].create([
            {'name': name, 'raw': BinaryBytes(content), 'mimetype': 'application/pdf', 'res_model': 'rz.pdf.bill.wizard'} for name, content in files])

    def test_several_files_at_once(self):
        other = self.env['res.partner'].create({'name': 'Lumen Lighting', 'is_company': True})
        first, second = (base64.b64decode(make_pdf(lines)) for lines in (['Nordwood Supplies', 'Invoice 8'], ['Lumen Lighting', 'Invoice 9']))
        unknown = base64.b64decode(make_pdf(['Somebody Else', 'Invoice 10']))
        files = self._files(('8.pdf', first), ('9.pdf', second), ('10.pdf', unknown), ('8 again.pdf', first), ('not a pdf.pdf', b'hello'))
        action = self.env['rz.pdf.bill.wizard'].create({'file_ids': [(6, 0, files.ids)]}).action_apply()
        self.assertEqual(action['params']['title'], '2 file(s) skipped')
        self.assertIn('8 again.pdf', action['params']['message'])
        self.assertIn('not a pdf.pdf', action['params']['message'])
        bills = self.env['account.move'].search(action['params']['next']['domain']).sorted('id')
        self.assertEqual([(b.move_type, b.state, b.partner_id, b.message_main_attachment_id.name) for b in bills], [
            ('in_invoice', 'draft', self.supplier, '8.pdf'), ('in_invoice', 'draft', other, '9.pdf'),
            ('in_invoice', 'draft', self.env['res.partner'], '10.pdf')], 'an unknown vendor is chosen on the bill, the others go on')
        self.assertEqual(bills[0].message_main_attachment_id.raw.content, first)
        self.assertFalse(files.exists(), 'the uploads are not kept twice')

    def test_one_file_opens_its_bill(self):
        files = self._files(('8.pdf', base64.b64decode(make_pdf(['Nordwood Supplies']))))
        action = self.env['rz.pdf.bill.wizard'].create({'file_ids': [(6, 0, files.ids)]}).action_apply()
        self.assertEqual(self.env['account.move'].browse(action['res_id']).partner_id, self.supplier)
        with self.assertRaises(UserError):
            self.env['rz.pdf.bill.wizard'].create({'file_ids': [(6, 0, self._files(('x.pdf', b'x')).ids)]}).action_apply()
        with self.assertRaises(UserError):
            self.env['rz.pdf.bill.wizard'].create({}).action_apply()

    def test_a_vendor_who_is_a_person(self):
        self.env['res.partner'].create({'name': 'Marta Lindqvist', 'supplier_rank': 1})
        self._apply(['Marta Lindqvist, translator', 'Invoice 12'])
        self.assertEqual(self.bill.partner_id.name, 'Marta Lindqvist')

    def test_found_by_vat(self):
        self._apply(['Invoice', 'VAT BE0477472701'])
        self.assertEqual(self.bill.partner_id, self.supplier)

    def test_the_vat_number_beats_a_longer_name(self):
        self.env['res.partner'].create({'name': 'Banque Internationale du Grand Commerce', 'is_company': True})
        self._apply(['INVOICE 9', 'VAT BE0477472701', 'Pay to: Banque Internationale du Grand Commerce'])
        self.assertEqual(self.bill.partner_id, self.supplier)

    def test_found_by_vat_printed_in_groups(self):
        for printed in ('BE 0477 472 701', 'BE0477.472.701', 'BE 0477-472-701', 'TVA : be 0477 472 701 - RPM Bruxelles'):
            with self.subTest(printed=printed):
                self.bill.partner_id = False
                self._apply(['Invoice', printed, 'Total 120.00'])
                self.assertEqual(self.bill.partner_id, self.supplier)

    def test_vat_saved_in_groups(self):
        # Odoo tidies the VAT number of a contact when it knows the format, not always
        self.env.cr.execute("UPDATE res_partner SET vat = 'BE 0477 472 701' WHERE id = %s", [self.supplier.id])
        self.supplier.invalidate_recordset(['vat'])
        self._apply(['Invoice', 'VAT BE0477472701'])
        self.assertEqual(self.bill.partner_id, self.supplier)

    def test_other_digits_are_not_a_vat_number(self):
        for printed in ('Ref ABE 0477 472 701', 'BE 0477 472 7013', 'BE 0477 472 Total 701'):
            with self.subTest(printed=printed), self.assertRaises(UserError):
                self._apply(['Invoice', printed])

    def test_unknown_supplier_and_scan_are_explained(self):
        with self.assertRaises(UserError):
            self._apply(['Unknown Company Ltd invoice'])
        blank = io.BytesIO()
        c = canvas.Canvas(blank)
        c.showPage()
        c.save()
        wizard = self.env['rz.pdf.bill.wizard'].create(
            {'move_id': self.bill.id, 'pdf': base64.b64encode(blank.getvalue()).decode()})
        with self.assertRaisesRegex(UserError, 'scan'):
            wizard.action_apply()

    def test_button_on_draft_bill_in_browser(self):
        self.browser_js(
            f'/web#model=account.move&id={self.bill.id}&view_type=form',
            """
            const t = setInterval(() => {
                const m = document.querySelector('.modal');
                if (m && m.textContent.includes('Invoice, Quote, Order OCR')) { clearInterval(t); console.log('test successful'); return; }
                const b = [...document.querySelectorAll('.o_statusbar_buttons button')]
                    .find(x => x.textContent.includes('Start from a PDF'));
                if (b && !b.disabled && !m) { b.click(); }
            }, 500);
            setTimeout(() => console.error('Start from a PDF window missing'), 20000);
            """,
            login='admin',
        )
