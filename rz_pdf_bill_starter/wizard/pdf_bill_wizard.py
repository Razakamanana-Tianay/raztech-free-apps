# © 2025 RazTech — License LGPL-3
import base64
import io
import unicodedata

from markupsafe import Markup

from odoo import _, fields, models
from odoo.exceptions import UserError

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

PREMIUM_URL = 'https://apps.odoo.com/apps/modules/17.0/smart_ocr_document_parser'


def _normalize(text):
    nfkd = unicodedata.normalize('NFKD', text or '')
    return ' '.join(''.join(c for c in nfkd if not unicodedata.combining(c)).lower().split())


class PdfBillWizard(models.TransientModel):
    _name = 'rz.pdf.bill.wizard'
    _description = 'Start a vendor bill from a PDF'

    move_id = fields.Many2one('account.move', ondelete='cascade', help='Empty: a new vendor bill is created.')
    pdf = fields.Binary(string='Supplier PDF', required=True)
    pdf_name = fields.Char()
    premium_url = fields.Char(default=PREMIUM_URL, readonly=True)

    def _text(self):
        if not pdfplumber:
            raise UserError(_("The Python library 'pdfplumber' is missing. Ask your administrator: pip install pdfplumber"))
        try:
            with pdfplumber.open(io.BytesIO(base64.b64decode(self.pdf))) as doc:
                text = '\n'.join(page.extract_text() or '' for page in doc.pages)
        except Exception as e:
            raise UserError(_("This file could not be read as a PDF (%s).", e)) from e
        if not text.strip():
            raise UserError(_("No text in this PDF: it is probably a scan or a photo. "
                              "Only PDFs with selectable text are supported."))
        return text

    def _find_supplier(self, text):
        """Longest supplier name, VAT or e-mail found in the text; never your own companies."""
        haystack = _normalize(text)
        own = self.env['res.company'].sudo().search([]).partner_id
        best, best_len = self.env['res.partner'], 0
        partners = self.env['res.partner'].search([('is_company', '=', True), ('id', 'not in', own.ids)])
        for partner in partners:
            for value in (partner.name, partner.vat, partner.email):
                key = _normalize(value)
                if len(key) >= 4 and len(key) > best_len and key in haystack:
                    best, best_len = partner, len(key)
        return best

    def action_apply(self):
        self.ensure_one()
        move = self.move_id
        if move and (move.state != 'draft' or move.move_type not in ('in_invoice', 'in_refund')):
            raise UserError(_("Start from a draft vendor bill."))
        supplier = self._find_supplier(self._text())
        if not supplier:
            raise UserError(_("The supplier was not found in this PDF. Check that it exists in Contacts as a "
                              "company, with the name, VAT number or e-mail printed on the invoice."))
        if not move:
            move = self.env['account.move'].create({'move_type': 'in_invoice'})
        name = self.pdf_name or 'supplier-invoice.pdf'
        attachment = self.env['ir.attachment'].create({
            'name': name, 'datas': self.pdf, 'mimetype': 'application/pdf',
            'res_model': 'account.move', 'res_id': move.id,
        })
        move.partner_id = supplier
        move.message_main_attachment_id = attachment
        move.message_post(body=Markup('%s <b>%s</b>') % (_('Supplier found in the PDF:'), supplier.display_name),
                          attachment_ids=attachment.ids)
        if self.move_id:
            return {'type': 'ir.actions.act_window_close'}
        return {'type': 'ir.actions.act_window', 'res_model': 'account.move', 'res_id': move.id,
                'view_mode': 'form', 'views': [(False, 'form')], 'target': 'current',
                'context': {'default_move_type': 'in_invoice'}}
