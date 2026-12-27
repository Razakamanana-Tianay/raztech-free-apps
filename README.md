# RazTech free apps for Odoo 19.0

WhatsApp button, vendor bills from PDFs, and sale margins for Odoo Community and Enterprise. Free, LGPL-3, one folder per module.

| Module | What it does | Going further |
|---|---|---|
| [`rz_whatsapp_click_to_chat`](rz_whatsapp_click_to_chat) | WhatsApp button on quotations, invoices and contacts: opens WhatsApp with a ready message and the document link. Overdue invoices on one list, on the phone too, with a reminder ready for each customer | [WhatsApp API Integration](https://apps.odoo.com/apps/modules/19.0/auto_whatsapp_integration) |
| [`rz_sale_margin_insights`](rz_sale_margin_insights) | Margin % column, lowest price that still reaches your target on each line, low-margin warning and margin analysis | [Margin Discount Approval](https://apps.odoo.com/apps/modules/19.0/sale_profit_guardian) |
| [`rz_pdf_bill_starter`](rz_pdf_bill_starter) | Vendor found from the supplier PDF, PDF attached next to the bill; several PDFs at once, one draft bill each (needs `pdfplumber`) | [Invoice, Quote, Order OCR](https://apps.odoo.com/apps/modules/19.0/smart_ocr_document_parser) |

Languages: English, French, Spanish, Portuguese, Arabic, German, Italian, Dutch.

![Overdue invoices with a WhatsApp reminder](rz_whatsapp_click_to_chat/static/description/f_overdue.png)

## Guides

- [How to connect WhatsApp to Odoo](docs/connect-whatsapp-to-odoo.md): the simple way, the Cloud API, and why it does not work
- [How to follow up a quotation without an answer on WhatsApp](docs/quotation-follow-up-whatsapp-odoo.md)
- [How to remind customers of overdue invoices on WhatsApp](docs/overdue-invoice-reminder-whatsapp-odoo.md)
- [How to import supplier PDF invoices into vendor bills](docs/import-supplier-pdf-invoices-odoo.md)
- [How to check Peppol e-invoices against your purchase orders](docs/check-peppol-e-invoices-odoo.md)
- [How to control margins and discounts on quotations](docs/margin-and-discount-control-odoo.md)

## Install

1. Choose the branch of your Odoo version: `17.0`, `18.0`, `19.0` or `20.0`.
2. Copy the folder of the module into your addons path (on Odoo.sh, add this repository as a submodule).
3. In Odoo, update the list of apps, then install the module.

A question or a problem? tianay.razakamanana.mu@gmail.com
