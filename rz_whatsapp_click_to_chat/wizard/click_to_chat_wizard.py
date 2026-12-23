# © 2025 RazTech — License LGPL-3
import re
from urllib.parse import quote

from markupsafe import Markup

from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools.misc import format_date, formatLang


def _digits(number):
    return re.sub(r'\D', '', number or '')


class ClickToChatWizard(models.TransientModel):
    _name = 'rz.wa.click.wizard'
    _description = 'Open a WhatsApp chat'

    res_model = fields.Char(required=True)
    res_id = fields.Integer(required=True)
    partner_id = fields.Many2one('res.partner', string='Customer')
    phone = fields.Char(string='WhatsApp Number', required=True,
                        help='With the country code, e.g. +33 6 12 34 56 78.')
    message = fields.Text(string='Message', required=True)
    overdue = fields.Boolean(default=lambda self: bool(self.env.context.get('rz_wa_overdue')))

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        model, res_id = self.env.context.get('active_model'), self.env.context.get('active_id')
        if not model or not res_id or model not in self.env:
            return res
        record = self.env[model].browse(res_id).exists()
        if not record:
            return res
        partner = record if model == 'res.partner' else record.partner_id
        res.update({
            'res_model': model,
            'res_id': record.id,
            'partner_id': partner.id,
            'phone': (partner['mobile'] if 'mobile' in partner._fields else '') or partner.phone or '',
            'message': self._default_message(record, partner),
        })
        return res

    @api.model
    def _default_message(self, record, partner):
        company = self.env.company.name
        hello = _('Hello %s,', partner.name) if partner.name else _('Hello,')
        if record._name == 'res.partner':
            return f"{hello}\n\n\n{company}"
        link = record.get_base_url() + record.get_portal_url()
        amount = f"{record.amount_total:,.2f} {record.currency_id.name}"
        if record._name == 'sale.order':
            body = _('Here is your quotation %(name)s (%(amount)s):', name=record.name, amount=amount)
        elif self.env.context.get('rz_wa_overdue') and record.payment_state in ('not_paid', 'partial'):
            return self._overdue_message(record, partner, hello, company)
        else:
            body = _('Here is your invoice %(name)s (%(amount)s):', name=record.name or '', amount=amount)
        return f"{hello}\n\n{body}\n{link}\n\n{company}"

    @api.model
    def _overdue_message(self, invoice, partner, hello, company):
        """A friendly reminder. Every invoice this customer is late with goes in the same message: one chat, not five."""
        late = invoice.rz_wa_late_with_it()
        if len(late) == 1:
            body = _('A friendly reminder: your invoice %(name)s was due on %(date)s. %(amount)s are still to be paid.',
                     name=invoice.name, date=format_date(self.env, invoice.invoice_date_due),
                     amount=formatLang(self.env, invoice.amount_residual, currency_obj=invoice.currency_id))
            links = invoice.get_base_url() + invoice.get_portal_url()
        else:
            body = _('A friendly reminder: these invoices are past their due date.')
            links = '\n\n'.join('%s · %s · %s\n%s' % (
                move.name, format_date(self.env, move.invoice_date_due),
                formatLang(self.env, move.amount_residual, currency_obj=move.currency_id),
                move.get_base_url() + move.get_portal_url()) for move in late)
        end = _('If you have paid in the meantime, please ignore this message. Thank you!')
        return f"{hello}\n\n{body}\n{links}\n\n{end}\n{company}"

    def action_open(self):
        """Open WhatsApp (app or Web) on the customer's chat with the message ready to send."""
        self.ensure_one()
        number = _digits(self.phone)
        if len(number) < 8:
            raise UserError(_("Enter the WhatsApp number with its country code, e.g. +33 6 12 34 56 78."))
        record = self.env[self.res_model].browse(self.res_id)
        records = record.rz_wa_late_with_it() if self.overdue and self.res_model == 'account.move' else record
        for record in records.filtered(lambda r: hasattr(r, 'message_post')):
            record.message_post(body=Markup('%s <b>+%s</b>') % (_('WhatsApp chat opened with'), number),
                                message_type='comment', subtype_xmlid='mail.mt_note')
        if self.overdue:
            records.rz_wa_reminded = fields.Date.context_today(self)
        return {
            'type': 'ir.actions.act_url',
            'url': f'https://wa.me/{number}?text={quote(self.message)}',
            'target': 'new',
        }
