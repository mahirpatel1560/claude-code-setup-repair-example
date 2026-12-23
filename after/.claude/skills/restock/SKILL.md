---
name: restock
description: Drafts a supplier order from the stock file. Use when someone asks what to reorder, what is running low, or for an order list.
---
1. Call the `low_stock` tool. It returns every part at or under its reorder level.
2. Group the parts by supplier.
3. For each part, order enough to reach twice the reorder level.
4. Write one plain-text order per supplier in `orders/`. Do not send it: a person at the shop does that.
