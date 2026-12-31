# © 2025 RazTech — License LGPL-3
import io
import re
import unicodedata

from markupsafe import Markup

from odoo import _, fields, models
from odoo.exceptions import UserError
from odoo.tools.binary import BinaryBytes

try:
    import pdfplumber
except ImportError:
    pdfplumber = None


def _normalize(text):
    nfkd = unicodedata.normalize('NFKD', text or '')
    return ' '.join(''.join(c for c in nfkd if not unicodedata.combining(c)).lower().split())


def _compact(text):
    return re.sub(r'[\W_]', '', text or '').lower()


def _vat_in(vat, haystack, packed):
    """Whether this VAT number is printed in the text, however it is grouped: BE0477472701, BE 0477 472 701, BE0477.472.701.
    packed: the text without spaces and signs, to rule most vendors out quickly."""
    if len(vat) < 8 or vat not in packed:
        return False
    # The whole number, and not a part of a longer one: digits that only meet once the spaces are gone do not count
    return bool(re.search(r'(?<![^\W_])' + r'[\s.\-/]{0,3}'.join(map(re.escape, vat)) + r'(?![^\W_])', haystack))


# Words that are printed on any invoice: a vendor with such a name is only found by its VAT number or e-mail
EVERYDAY = set("""total facture invoice bill date page client customer order commande price prix rechnung factura fattura factuur montant amount
number numero gesamt kunde cliente totale importe service services transport livraison delivery france paris bank banque""".split())


def _named(key, haystack):
    """Whether this name or e-mail is in the text as whole words: "Arts" is not in "parts"."""
    return bool(re.search(r'(?<!\w)' + re.escape(key) + r'(?!\w)', haystack))


class PdfBillWizard(models.TransientModel):
    _name = 'rz.pdf.bill.wizard'
    _description = 'Start a vendor bill from a PDF'

    move_id = fields.Many2one('account.move', ondelete='cascade', help='Empty: a new vendor bill is created.')
    pdf = fields.Binary(string='Supplier PDF')
    pdf_name = fields.Char()
    file_ids = fields.Many2many('ir.attachment', string='Choose the PDFs', help='One draft bill is made for each file.')

    def _text(self, content):
        if not pdfplumber:
            raise UserError(_("The Python library 'pdfplumber' is missing. Ask your administrator: pip install pdfplumber"))
        try:
            with pdfplumber.open(io.BytesIO(content)) as doc:
                text = '\n'.join(page.extract_text() or '' for page in doc.pages)
        except Exception as e:
            raise UserError(_("This file could not be read as a PDF (%s).", e)) from e
        if not text.strip():
            raise UserError(_("No text in this PDF: it is probably a scan or a photo. "
                              "Only PDFs with selectable text are supported."))
        return text

    def _find_supplier(self, text):
        """The vendor whose VAT number is printed, else the longest name or e-mail found; never your own companies."""
        Partner = self.env['res.partner']
        haystack = _normalize(text)
        others = [('id', 'not in', self.env['res.company'].sudo().search([]).partner_id.ids)]
        found = self._longest_in(haystack, Partner.search(others + ['|', ('is_company', '=', True), ('supplier_rank', '>', 0)]))
        if not found and Partner._fields['is_company'].compute:
            # Odoo 20 calls a contact a company only when it has a VAT number: look at the others too
            found = self._longest_in(haystack, Partner.search(others + [('parent_id', '=', False), ('user_ids', '=', False)]))
        return found

    @staticmethod
    def _longest_in(haystack, partners):
        packed = _compact(haystack)
        by_vat = partners.filtered(lambda p: p.vat and _vat_in(_compact(p.vat), haystack, packed))
        if by_vat:  # the bank or the carrier may be printed too, with a longer name: the VAT number decides
            partners = by_vat
        best, best_len = by_vat[:1], 0
        for partner in partners:
            for value in (partner.name, partner.email):
                key = _normalize(value)
                if len(key) >= 4 and len(key) > best_len and key not in EVERYDAY and key in haystack and _named(key, haystack):
                    best, best_len = partner, len(key)
        return best

    def action_apply(self):
        self.ensure_one()
        if self.file_ids and not self.move_id:
            return self._start_bills()
        if not self.pdf:
            raise UserError(_("Add the PDF first."))
        move = self.move_id
        if move and (move.state != 'draft' or move.move_type not in ('in_invoice', 'in_refund')):
            raise UserError(_("Start from a draft vendor bill."))
        content = self.pdf.content
        supplier = self._find_supplier(self._text(content))
        if not supplier:
            raise UserError(_("The supplier was not found in this PDF. Check that it exists in Contacts as a "
                              "company or a vendor, with the name, VAT number or e-mail printed on the invoice."))
        move = self._start_bill(self.pdf_name or 'supplier-invoice.pdf', content, supplier, move)
        if self.move_id:
            return {'type': 'ir.actions.act_window_close'}
        return self._open(move)

    def _start_bill(self, name, content, supplier, move=None):
        """Draft bill with the PDF beside it; without a supplier, the bill waits for a person to choose it."""
        move = move or self.env['account.move'].create({'move_type': 'in_invoice'})
        attachment = self.env['ir.attachment'].create({
            'name': name, 'raw': BinaryBytes(content), 'mimetype': 'application/pdf', 'res_model': 'account.move', 'res_id': move.id})
        if supplier:
            move.partner_id = supplier
            note = Markup('%s <b>%s</b>') % (_('Supplier found in the PDF:'), supplier.display_name)
        else:
            note = _('The supplier was not found in the PDF: choose it on the bill.')
        move.message_main_attachment_id = attachment
        move.message_post(body=note, attachment_ids=attachment.ids)
        return move

    def _start_bills(self):
        """One draft bill per file. A file that cannot be read is named, and does not stop the others."""
        bills, refused, seen = self.env['account.move'], [], set()
        for file in self.file_ids:
            content = file.raw.content if file.raw else b''
            if content in seen:
                refused.append((file.name, _("The same file was added twice.")))
                continue
            seen.add(content)
            try:
                text = self._text(content)
            except UserError as e:
                refused.append((file.name, e.args[0]))
                continue
            bills |= self._start_bill(file.name, content, self._find_supplier(text))
        self.file_ids.filtered(lambda f: f.res_model == self._name).unlink()  # the bills have their own copies
        if not bills:
            raise UserError('\n'.join(f'{name}: {why}' for name, why in refused))
        action = self._open(bills)
        if refused:
            return {'type': 'ir.actions.client', 'tag': 'display_notification', 'params': {
                'title': _('%s file(s) skipped', len(refused)), 'message': '\n'.join(f'{name}: {why}' for name, why in refused),
                'type': 'warning', 'sticky': True, 'next': action}}
        return action

    def _open(self, bills):
        action = {'type': 'ir.actions.act_window', 'name': _('Draft Bills'), 'res_model': 'account.move', 'target': 'current',
                  'context': {'default_move_type': 'in_invoice'}}
        if len(bills) == 1:
            return dict(action, res_id=bills.id, view_mode='form', views=[(False, 'form')])
        return dict(action, view_mode='list,form', views=[(self.env.ref('account.view_in_invoice_bill_tree').id, 'list'), (False, 'form')],
                    domain=[('id', 'in', bills.ids)])
