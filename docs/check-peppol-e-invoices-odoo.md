# How to check Peppol e-invoices against your purchase orders in Odoo

Odoo can receive supplier invoices from Peppol, and in France from the platform it connects to. Each one becomes a **draft vendor bill**, with its lines, its total and its file. Nobody types anything. That is why the next question matters: who checks the bill before it is paid?

## What to look at on each draft

1. **The price.** Open the purchase order next to the bill and compare the unit prices. In our tests on Odoo 17 to 20, a bill 20 % above its order came in as a normal draft, without a warning about the price.
2. **What you received.** On the purchase order, compare the *Received* and *Billed* columns.
3. **The bank account.** Look at *Recipient Bank* on the bill. In the same tests, an account that the supplier never used before was added to the supplier from the e-invoice. If it is new to you, call the supplier on a number you already had.
4. **The same invoice twice.** A supplier may send a PDF by e-mail and the same invoice through Peppol. Odoo shows a warning when the supplier and the number are the same: do not close it without looking.
5. **The supplier.** When the sender is not in your contacts, Odoo creates the contact from the e-invoice. So a new name in *Vendor* proves nothing: ask who in your company bought from them. The same supplier can also get a second contact, when it sends from another network address. Search your contacts by VAT number from time to time.

## Link the bill to its order by hand

When the bill has no order:

1. Open the draft bill.
2. In **Auto-Complete**, choose the purchase order. Odoo adds the lines of the order to the bill, so remove the ones you now have twice.
3. Compare the total with the one on the invoice of the supplier before you confirm.

## Let Odoo do it on arrival

[Invoice, Quote, Order OCR](https://apps.odoo.com/apps/modules/19.0/smart_ocr_document_parser) does these checks when the e-invoice arrives, on the draft Odoo made:

- **All right:** the bill is linked to its order, and ready to confirm.
- **A difference:** the reason is written on the bill, and it cannot be confirmed before somebody looked at it.
- **The goods are not here yet:** it waits, and is completed when they arrive.
- **A copy:** it says which bill it repeats.
- **A company you never bought from:** the first bill waits until somebody says that you know them.

![A draft bill stopped because its price is higher than ordered](img/check-peppol-e-invoice-odoo.png)

The app does not receive or send e-invoices: the connection to Peppol or to the French platform stays the one of Odoo.

---
[All free apps](../README.md)
