# How to connect WhatsApp to Odoo 17, 18, 19 and 20

There are two ways, and the right one depends on how many messages you send.

| | Open WhatsApp from Odoo | Connect the WhatsApp Cloud API |
|---|---|---|
| What happens | A button opens WhatsApp with the message ready, you press send | Odoo sends and receives by itself |
| Meta account | Not needed | WhatsApp Business account needed |
| Replies | On your phone | In Odoo, for the whole team |
| Cost of messages | None | Meta's own prices |
| Before you start | Phone numbers in your contacts | An account at Meta and a number for the business |

## The simple way: a WhatsApp button

1. Give your customers a phone number **with its country code**, for example `+33 6 12 34 56 78`. Without it, WhatsApp cannot find the chat.
2. Install [WhatsApp Click to Chat](../rz_whatsapp_click_to_chat), free, LGPL-3.
3. Open a quotation or an invoice and click **WhatsApp**. The message has the customer name, the number, the amount and the link to the document.

A WhatsApp link is only an address: `https://wa.me/33612345678?text=Hello`. You can build one by hand, without any app: the number has its country code, no `+`, no space and no leading zero.

## The complete way: the Cloud API

The Cloud API is the official service of Meta. A module talks to it directly, or through a broker that adds its own subscription. Here are the values you need, whatever the module.

| Value | Where to find it |
|---|---|
| Phone Number ID | Meta for Developers > your app > WhatsApp > API Setup |
| WhatsApp Business Account ID | Same page |
| Access token | Same page for a test; for a permanent one, create a *system user* in Meta Business Suite |
| App Secret | Your app > App settings > Basic |

1. On [developers.facebook.com](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started), create an app with the WhatsApp product and add your business number.
2. Copy the four values into Odoo.
3. In Meta, open **WhatsApp > Configuration > Webhook**. Paste the callback address and the verify token given by your module, then subscribe to the field **messages**. Without this step you can send, but replies never arrive. Subscribe to **user_preferences** too: Meta tells you there when a customer stops your offers from inside WhatsApp.
4. Write to your number from another phone. The message must appear in Odoo.

![The connection form in Odoo, with its steps](img/connect-whatsapp-cloud-api-odoo.png)

## Let the customer sign and pay from the message

Odoo already has a page for each quotation and invoice, where the customer can sign and pay. WhatsApp only has to open it.

1. In Sales > Configuration > Settings, switch on **Online Signature**, **Online Payment**, or both. Each quotation can have its own choice, and the share to pay before the order is confirmed.
2. Switch on a payment provider in Invoicing > Configuration > Payment Providers. Without one, the customer can read and sign, not pay.
3. Check that your Odoo has a public `https` address: the link opens on a phone, outside your network.
4. Send the link. By hand, click **Preview** on the quotation and copy the address. With the Cloud API, put it under a button: a *call to action* message within 24 hours of the customer's last message, an approved template with a *URL button* after that.

The address has a key in it: whoever has the link can open the document. Send it to the customer only, not in a group.

## Send photos and files

WhatsApp accepts few formats. Check them before you blame the connection.

| | Formats | Largest size |
|---|---|---|
| Photo | JPEG, PNG | 5 MB |
| Video | MP4, 3GP | 16 MB |
| Sound | AAC, AMR, MP3, M4A, OGG | 16 MB |
| Document | PDF, Word, Excel, PowerPoint, text | 100 MB |

A photo taken with an iPhone is often in the HEIC format: save it as JPEG first. Like free text, a file can be sent within 24 hours of the customer's last message.

## When a customer asks you to stop

The [rules of WhatsApp](https://whatsappbusiness.com/policy) ask every business to respect it. Customers who are not heard can block or report your number, and Meta can then limit what you send.

- Put a **Stop** button on your automatic reminders, and accept the word STOP as well.
- Confirm once, then send nothing automatic. A person can still answer a question.
- Error **131050** means that this customer stopped your marketing messages in WhatsApp. Do not send them again.

### Why it does not work: the usual reasons

- **It stopped after one day.** The token shown on the API Setup page is temporary. Use the token of a system user.
- **I can send but I receive nothing.** The webhook is not subscribed to *messages*, or your Odoo cannot be reached from the internet over HTTPS.
- **My message is refused.** More than 24 hours after the last message of the customer, only an approved template can be sent.
- **A customer writes and I see no number.** WhatsApp lets people hide their number behind a username. Your module must accept messages without a phone number.
- **An old version of the API.** Meta removes each version after a while. Check which one your module uses.

Odoo Enterprise has its own WhatsApp app. On Community, or if you want orders read in the messages, quotations signed and paid from the chat, reminders that go out alone and a shared team inbox, there is [WhatsApp Cloud API Inbox](https://apps.odoo.com/apps/modules/18.0/auto_whatsapp_integration) (paid once, no broker).

---
Next: [follow up quotations without an answer](quotation-follow-up-whatsapp-odoo.md) · [remind customers of overdue invoices on WhatsApp](overdue-invoice-reminder-whatsapp-odoo.md) · [All free apps](../README.md)
