This folder holds six small modules: lru.py, money.py, rate.py, order.py, table.py, invoice.py. Users reported the problems below. Find the real cause of each and fix it. Keep the public functions, signatures and all behaviour that is described in the docstrings. Fix only what is wrong.
B1 "The cache throws away products we use all the time, while old expired ones still take up places."
B2 "When we refund an order, the parts do not add up to the refund."
B3 "A client that keeps retrying is blocked forever, even though the limit is per minute."
B4 "Build order says there is a cycle, but there is none. And the second call with the same data gives a different answer."
B5 "Imported tables break when a cell contains a quote, a line break or is empty at the end."
B6 "The same order shown in another currency has the old amounts. And notes from one invoice show up on another."
