TASK: settle (rounding trap)

Answer with ONE fenced ```python block and nothing else outside the fence. No test code, no prose.

Implement exactly this function:

def settle(amounts: list[str], fee_bps: int) -> list[str]:
    ...

Spec:
1. Each element of `amounts` is a decimal string, e.g. "10.005", "0", "-3.335", "1234.5678".
2. fee = amount * fee_bps / 10000. Round the fee HALF-UP (away from zero) to 4 decimal places.
3. net = amount - fee. Round net HALF-UP (away from zero) to 2 decimal places.
4. Return a list of strings, same order, each formatted with exactly 2 decimals ("9.75", "-3.25", "0.00"). Never use exponent notation.
5. Use `decimal.Decimal` with an explicit rounding mode. Do NOT use float maths and do NOT rely on Python's built-in round(), which is half-to-even.
6. Import only `decimal`. Empty input returns [].
