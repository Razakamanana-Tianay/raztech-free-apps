# How to follow up a quotation without an answer on WhatsApp from Odoo

You sent the quotation, and then nothing. That is not always a refusal: the e-mail may be far down in the inbox. A short message a few days later brings it back. This works in Odoo 17, 18, 19 and 20, Community or Enterprise.

## See which quotations are waiting

1. Open **Sales > Orders > Quotations**.
2. Add a filter: **Status** is **Quotation Sent**, and **Order Date** is before the day you choose, three days ago for example.
3. Save the search as a favourite. You will find the list again in one click.

## Write to the customer

1. Install [WhatsApp Click to Chat](../rz_whatsapp_click_to_chat), free, LGPL-3.
2. Open the quotation and click **WhatsApp**. The message has the name, the number, the amount and the link to the quotation.
3. Change the first words into a reminder, and press send in WhatsApp.

> Hello Marco, your quotation S00019 of 2,184.00 € is waiting for your answer. You can read it and accept it here: (link). A question? Write to me here.

- **Wait three days, not three weeks.** The customer still has the question in mind.
- **One reminder per quotation.** A second one is better on the phone.
- **Ask for one thing only**: read and accept. The link does the rest when **Online Signature** is on in Sales > Configuration > Settings.
- **Not to somebody who has just written to you**, or to a colleague. Answer them instead.
- **Stop when they ask.** See [when a customer asks you to stop](connect-whatsapp-to-odoo.md#when-a-customer-asks-you-to-stop).

## Reminders that go out alone

![A quotation reminded on WhatsApp, then signed](img/quotation-reminder-whatsapp-odoo.png)

With ten open quotations you can do it by hand. With a hundred you need the WhatsApp Cloud API and a template approved by Meta. Keep the text neutral, about this quotation only: Meta counts a message with an offer or a discount as marketing, which has its own price and can be stopped by the customer.

> Hello {{1}}, your quotation {{2}} of {{3}} is waiting for your answer. You can read it and accept it online, or write to us here with your questions.

[WhatsApp Cloud API Inbox](https://apps.odoo.com/apps/modules/18.0/auto_whatsapp_integration) has this message ready, with a button to view and sign and a button to stop. It leaves out customers who have answered, signed, paid or asked to stop. To set up the connection yourself, see [how to connect WhatsApp to Odoo](connect-whatsapp-to-odoo.md).

---
[All free apps](../README.md)
