# Lantern Street Bikes
Stock tool for a made-up bike shop. Python 3, no packages to install.

- Run the tests with `python3 -m unittest discover -s tests`.
- `data/stock.csv` is the only copy of the stock count. Read it with the `low_stock` tool. A person changes the numbers.
- Orders are drafts in `orders/`. Never send one.
- Keys stay in the shell environment, never in a file here.
