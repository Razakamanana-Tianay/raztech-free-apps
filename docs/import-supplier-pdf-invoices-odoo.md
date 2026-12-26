# How to import supplier PDF invoices into Odoo vendor bills

Four ways, from typing to fully read. They all work in Odoo 17, 18, 19 and 20.

| | What you still type | Cost |
|---|---|---|
| By hand | Everything | None |
| Vendor found, PDF next to the bill | The lines | None ([free app](../rz_pdf_bill_starter)) |
| Odoo's document digitization | What was not read | [Credits, one per document](https://www.odoo.com/documentation/18.0/applications/finance/accounting/vendor_bills/invoice_digitization.html) |
| Read on your own server | What was not read | [An app paid once](https://apps.odoo.com/apps/modules/18.0/smart_ocr_document_parser) |

## First, look at your PDFs

Open an invoice and try to select a word with the mouse.

- **You can select it:** the PDF contains text. It can be read exactly, without OCR.
- **You cannot:** it is a picture (a scan or a photo). It needs OCR, which can take a 6 for a 9: the total must be checked.
- **It is a Factur-X, ZUGFeRD or UBL invoice:** the figures are stored in the file. No reading is needed at all, and Odoo imports many of them by itself. [Check them all the same](check-peppol-e-invoices-odoo.md).

## The free way

1. Install the Python library: `pip install pdfplumber` (on Odoo.sh, add it to `requirements.txt`).
2. Install [PDF to Draft Vendor Bill](../rz_pdf_bill_starter), free, LGPL-3.
3. Open **Invoicing > Vendors > Bills from PDFs** and choose one or several files. Each becomes a draft bill with its vendor, and the PDF stays next to it while you type.

![A draft bill next to its PDF](../rz_pdf_bill_starter/static/description/f_side.png)

For the vendor to be found, its name, VAT number or e-mail must be in Odoo as printed on the invoice.

## Checks worth doing on every bill

Whatever tool you use, these six catch most mistakes:

1. **Does quantity × price give the line total, and do the lines give the untaxed total?** A misread digit shows here.
2. **Is it already in Odoo?** Same supplier, same number.
3. **Is it what you ordered?** Compare the prices and quantities with the purchase order.
4. **Did you receive it?** On the purchase order, compare the *Received* and *Billed* columns before you confirm the bill. With the product's control policy set to *On received quantities*, Odoo proposes only what came in.
5. **Is the bank account the usual one?** A changed account number is the classic invoice fraud. Call the supplier on a number you already had, never on the one printed on the new invoice.
6. **Is the account right?** Rent, electricity and phone bills have no product: each needs its expense account.

![Bills compared with the goods received, with what is missing](img/bill-not-received-odoo.png)

![Bills without products, each with its expense account](img/expense-bills-without-product-odoo.png)

[Invoice, Quote, Order OCR](https://apps.odoo.com/apps/modules/18.0/smart_ocr_document_parser) does these six by itself and stops only the bills that need you. A bill that comes before its goods waits, and is created on its own when they arrive. With its add-on [Scanned Invoice OCR](https://apps.odoo.com/apps/modules/18.0/smart_ocr_scan) it reads scans and photos too.

---
[All free apps](../README.md)
