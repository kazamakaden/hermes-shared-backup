engine: auto
kind: deep

# TASK: แก้บั๊กฟังก์ชัน median()

ไฟล์ /tmp/b2b_demo/median_buggy.py (โค้ดปัจจุบัน):
```python
def median(nums):
    nums = sorted(nums)
    n = len(nums)
    return nums[n // 2]
```
test ที่ต้องผ่าน (/tmp/b2b_demo/test_median.py):
- median([3,1,2]) == 2
- median([1,2,3,4]) == 2.5   <-- ตอนนี้คืน 3 (ผิด)
- median([5]) == 5
- median([2,2,2,2]) == 2

ตอบเป็น code block เดียว คือไฟล์ median_buggy.py ที่แก้แล้ว (ห้ามอธิบายยาว อธิบายไม่เกิน 5 บรรทัด)
