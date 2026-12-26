# How to control margins and discounts on Odoo quotations

Odoo can show the margin of a quotation, but it does not stop one that loses money. Here is how to see it, then how to stop it, in Odoo 17, 18, 19 and 20.

## 1. Show the margin

1. In Odoo 17, 18 and 19, open **Sales > Configuration > Settings** and tick **Margins**. In Odoo 20 it is there from the start.
2. Check that your products have a **cost**. Without one, Odoo shows a margin of 100 %.
3. Open a quotation: the margin is under the total.

The margin is the untaxed price minus the cost, divided by the untaxed price. A product bought 60 and sold 100 has a margin of 40 %, not 67 %.

## 2. See the weak ones at a glance

[Sale Order Margin Report](../rz_sale_margin_insights), free, LGPL-3, adds the margin to the list of quotations, in red below your target. On each line it shows the **lowest price** that still reaches it.

![The lowest price on each line](../rz_sale_margin_insights/static/description/f_low.png)

To compute that price yourself: `lowest price = cost ÷ (1 − target margin)`. With a cost of 60 and a target of 25 %: 60 ÷ 0.75 = 80. If the line has a discount of 10 %, the price before discount is 80 ÷ 0.90 = 88.89.

## 3. Choose a limit people will accept

A limit that is too strict stops half the quotations, and everybody learns to approve without looking. Before you set one:

1. Take your quotations of the last three months.
2. Sort them by margin.
3. Put the limit where it stops only the deals you would have wanted to see. One in ten is a good start.

![Margin Check: what a limit would have stopped](img/margin-check-odoo.png)

## 4. Decide who may get more

One limit for everyone rarely holds: a reseller buys at 25 % off, a new customer should not. Three ways to say it in Odoo:

- **A price list for the group.** Create one with the discount of the resellers and set it on each customer, in **Sales & Purchase > Pricelist**. The price is right from the start, and nobody has to type a discount. In Settings, tick **Pricelists** first.
- **A customer tag.** Give your resellers the tag Resellers. You can then find them all in one click, and use the same tag for prices, mailings and limits.
- **A limit per group.** Say how far a salesperson may go for each of them, on top of the price list. Odoo does not do this itself; an approval app does.

Whatever you choose, decide who may put a customer in the group. If every salesperson can, there is no limit.

![One limit for everyone, another for resellers and architects](img/discount-limit-per-customer-odoo.png)

## 5. Stop them

- **A rule everybody follows.** Works in a team of three, not in a team of ten.
- **A maximum on the price list.** It does not cover a price typed by hand.
- **An approval step.** The quotation waits, a manager sees the figures and the reason, and decides. [Margin Discount Approval](https://apps.odoo.com/apps/modules/18.0/sale_profit_guardian) does this without Studio, and shows on your own quotations of the last 90 days what each limit would have stopped, with a limit of its own for resellers or for one customer.

![A quotation below the limit](img/quotation-below-margin-odoo.png)

Three traps to close, whatever you choose: a lower **unit price** is a discount too, a **discount on the whole order** does not appear on the lines, and a **cost typed lower** on the line improves the margin without selling better.

---
[All free apps](../README.md)
