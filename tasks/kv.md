Write a Python 3 module kv.py (standard library only): a small durable key-value store in ONE file.
class Store(path, clock=time.time): get(key, default=None), set(key, value, ttl=None), delete(key), keys(prefix=""), begin(), commit(), rollback(), snapshot(), compact(), close().
K1 Keys are texts, values are any JSON value (None too). delete returns True when the key existed. keys returns a sorted list.
K2 Values are isolated: changing a list or dict after set, or one returned by get, never changes the store.
K3 Transactions nest. rollback undoes only the innermost one. commit of an inner one merges it into the outer one, which can still be rolled back. Reads inside see its own changes. commit or rollback without begin raises RuntimeError.
K4 Outside a transaction every set or delete is durable when the call returns: a second Store opened on the same path, without close, sees it. Changes in a transaction become visible to a newly opened Store only when the outermost commit returns.
K5 Crash safety: the file may be cut off at ANY byte. Opening it must succeed and give the state after some whole number of durable steps. A multi-key transaction is never applied partly.
K6 After opening a cut-off file, new writes are durable and are read correctly by the next Store.
K7 A changed byte inside the last record is detected: that record is dropped, everything before it stays.
K8 ttl is in seconds. At clock() >= time of set + ttl the key no longer exists for get, delete, keys and snapshots taken later. Expiry survives reopening. A new set without ttl removes the old expiry.
K9 snapshot() returns an object with get(key, default=None) and keys(prefix="") showing the state at that moment, whatever happens later. Inside a transaction it includes the uncommitted changes.
K10 compact() rewrites the file so its size depends only on live data. State and expiry stay the same, and later writes are durable. RuntimeError inside a transaction.
