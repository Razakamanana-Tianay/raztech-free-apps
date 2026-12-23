# © 2025 RazTech — License LGPL-3
from odoo import _, api, fields, models


class AccountMove(models.Model):
    _inherit = 'account.move'

    rz_wa_days_late = fields.Integer(string='Days Late', compute='_compute_rz_wa_days_late')
    rz_wa_phone = fields.Char(string='WhatsApp', compute='_compute_rz_wa_phone')
    rz_wa_reminded = fields.Date(string='Last Reminder', copy=False, readonly=True,
                                 help='When a reminder was last opened in WhatsApp from the list of overdue invoices.')

    @api.depends('invoice_date_due')
    def _compute_rz_wa_days_late(self):
        today = fields.Date.context_today(self)
        for move in self:
            move.rz_wa_days_late = max((today - move.invoice_date_due).days, 0) if move.invoice_date_due else 0

    @api.depends('partner_id')
    def _compute_rz_wa_phone(self):
        for move in self:
            partner = move.partner_id
            move.rz_wa_phone = ('mobile' in partner._fields and partner['mobile']) or partner.phone or partner.commercial_partner_id.phone or False

    @api.model
    def _rz_wa_overdue_domain(self):
        # the same as the menu "Overdue on WhatsApp"
        return [('move_type', '=', 'out_invoice'), ('state', '=', 'posted'), ('payment_state', 'in', ('not_paid', 'partial')),
                ('invoice_date_due', '<', fields.Date.context_today(self)), ('amount_residual', '>', 0)]

    def rz_wa_late_with_it(self):
        """The overdue invoices of the same customer contact, this one first."""
        self.ensure_one()
        late = self.search(self._rz_wa_overdue_domain() + [
            ('partner_id', '=', self.partner_id.id), ('company_id', '=', self.company_id.id), ('id', '!=', self.id)], order='invoice_date_due, id')
        return self | late

    def action_rz_wa_remind(self):
        self.ensure_one()
        action = self.env['ir.actions.actions']._for_xml_id('rz_whatsapp_click_to_chat.action_rz_wa_click')
        action['name'] = _('Reminder on WhatsApp')
        action['context'] = {'active_model': 'account.move', 'active_id': self.id, 'rz_wa_overdue': True}
        return action
