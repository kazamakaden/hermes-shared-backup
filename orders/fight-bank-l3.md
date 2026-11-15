TASK: bank package (L3, multi-file)

Output THREE fenced python blocks and nothing else. Each block's FIRST line must be a comment naming its path, exactly:
# FILE: bank/__init__.py
# FILE: bank/models.py
# FILE: bank/bank.py

No prose, no explanation, no test code. Only these three files.

Package spec (package name: bank):

bank/__init__.py
- must re-export: Bank, Account, AccountError   (i.e. `from .bank import Bank` etc.)

bank/models.py
- `AccountError(Exception)`
- `Account` dataclass with fields: id: str, balance_cents: int = 0, txns: list = field(default_factory=list)
- Amounts are ALWAYS integer cents. Never use float for money.

bank/bank.py
- `class Bank:`
- `__init__(self, path: str | None = None)` — path is an optional JSON file used by save()/load()
- `open_account(account_id: str) -> Account` — creates with balance 0; duplicate id raises ValueError
- `deposit(account_id: str, cents: int) -> int` — cents must be int > 0 else ValueError; unknown id -> AccountError; returns new balance
- `withdraw(account_id: str, cents: int) -> int` — cents must be int > 0 else ValueError; insufficient funds -> AccountError (balance unchanged); returns new balance
- `transfer(src: str, dst: str, cents: int, idem_key: str | None = None) -> str` — moves money, appends a txn dict {"kind":"transfer","from":src,"to":dst,"cents":cents} to BOTH accounts' txns.
  * insufficient funds or unknown account -> AccountError and NO change to either account
  * if idem_key is given and was already used, the call must be a NO-OP that returns "replayed" (money must NOT move twice)
  * a fresh successful transfer returns "ok"
- `balances() -> dict[str, int]` — id -> balance_cents
- `total() -> int` — sum of all balances
- `save() -> None` — writes JSON to self.path (raise ValueError if path is None)
- `load() -> None` — classmethod or instance method that restores state from the JSON file

Import only stdlib (json, dataclasses, os, etc.).
