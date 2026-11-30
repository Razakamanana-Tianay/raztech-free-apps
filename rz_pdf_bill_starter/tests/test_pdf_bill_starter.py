# © 2025 RazTech — License LGPL-3
import base64
import io
from unittest import skipIf

from odoo.exceptions import UserError
from odoo.tests import HttpCase, tagged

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

    def test_menu_creates_the_bill(self):
        wizard = self.env['rz.pdf.bill.wizard'].create({'pdf': make_pdf(['Nordwood Supplies', 'Invoice 7'])})
        action = wizard.action_apply()
        bill = self.env['account.move'].browse(action['res_id'])
        self.assertEqual((bill.move_type, bill.state, bill.partner_id), ('in_invoice', 'draft', self.supplier))
        self.assertTrue(bill.message_main_attachment_id)

    def test_found_by_vat(self):
        self._apply(['Invoice', 'VAT BE0477472701'])
        self.assertEqual(self.bill.partner_id, self.supplier)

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
                if (m && m.textContent.includes('See Smart PDF Import')) { clearInterval(t); console.log('test successful'); return; }
                const b = [...document.querySelectorAll('.o_statusbar_buttons button')]
                    .find(x => x.textContent.includes('Start from a PDF'));
                if (b && !b.disabled && !m) { b.click(); }
            }, 500);
            setTimeout(() => console.error('Start from a PDF window missing'), 20000);
            """,
            login='admin',
        )
