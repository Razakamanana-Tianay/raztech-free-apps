# How to remind customers of overdue invoices on WhatsApp from Odoo

Your customers already write to you on WhatsApp? Then a short message there, with the link to pay, is the simplest reminder. You can send it from Odoo 17, 18, 19 or 20, Community or Enterprise, without any API.

![Overdue invoices with a Remind button](../rz_whatsapp_click_to_chat/static/description/f_overdue.png)

1. Install [WhatsApp Click to Chat](../rz_whatsapp_click_to_chat), free, LGPL-3.
2. Open **Invoicing > Customers > Overdue on WhatsApp**. Every late invoice is there, with the days and the amount still due.
3. Click **Remind**. All the late invoices of this customer are in one message, each with its link to view and pay it.
4. Read it, change it if you like, and press send in WhatsApp. Odoo notes the date of the last reminder on the invoice, so nobody is reminded twice by mistake.

On a phone the list becomes cards: one thumb is enough.

## A message that works

> Hello Sarah, a short reminder: invoice INV/2026/00012 of 1,290.00 € was due on 22 November. You can view and pay it here: (link). Already paid? Then please forget this message. Thank you!

- Say the number, the amount and the date. Nobody wants to search.
- Give the link. Fewer steps, faster payment.
- Leave a way out: the payment may have crossed your message.
- Write only to customers who gave you their number for this kind of contact, during working hours.

## Sending them without anyone

This app opens WhatsApp and you press send. To send reminders automatically, a chosen number of days after the due date, you need the WhatsApp Cloud API and a template approved by Meta: see [how to connect WhatsApp to Odoo](connect-whatsapp-to-odoo.md).

---
Next: [follow up quotations without an answer](quotation-follow-up-whatsapp-odoo.md) · [All free apps](../README.md)
