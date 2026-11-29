# © 2025 RazTech — License LGPL-3
import re
from urllib.parse import quote

from markupsafe import Markup

from odoo import _, api, fields, models
from odoo.exceptions import UserError

PREMIUM_URL = 'https://apps.odoo.com/apps/modules/18.0/auto_whatsapp_integration'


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
    premium_url = fields.Char(default=PREMIUM_URL, readonly=True)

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
        else:
            body = _('Here is your invoice %(name)s (%(amount)s):', name=record.name or '', amount=amount)
        return f"{hello}\n\n{body}\n{link}\n\n{company}"

    def action_open(self):
        """Open WhatsApp (app or Web) on the customer's chat with the message ready to send."""
        self.ensure_one()
        number = _digits(self.phone)
        if len(number) < 8:
            raise UserError(_("Enter the WhatsApp number with its country code, e.g. +33 6 12 34 56 78."))
        record = self.env[self.res_model].browse(self.res_id)
        if hasattr(record, 'message_post'):
            record.message_post(body=Markup('%s <b>+%s</b>') % (_('WhatsApp chat opened with'), number),
                                message_type='comment', subtype_xmlid='mail.mt_note')
        return {
            'type': 'ir.actions.act_url',
            'url': f'https://wa.me/{number}?text={quote(self.message)}',
            'target': 'new',
        }
