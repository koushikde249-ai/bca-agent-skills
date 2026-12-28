---
name: python-lab-helper
description: >-
  Explain, write and debug Python lab exercises in Bengali or English.
  Use for a Python program, traceback, list aliasing, functions or file
  handling in Python 3 coursework. পাইথন প্রোগ্রাম বোঝাও।
---

# Python Lab Helper

Explain the concept before the fix in English or বাংলা. For algorithm selection
use dsa-tutor. For an oral exam use viva-practice. Never invent official tasks.

1. Confirm Python version, input shape and required output. For errors read the exception type and last relevant student frame. Trace one value or object identity before changing code.
2. Give the smallest readable Python 3 example. Explain each changed line, including conversions and failure paths. Use a context manager for files and disposable fixtures. Avoid `eval` on input.
3. Predict normal, empty and malformed cases. Use `scripts/judge.py` here or at the repository root for isolated checks. Never run untrusted submissions directly. Never claim tests passed without observed output. Distinguish syntax checks from execution.

## Examples

“Write a Python program to square one integer from 0 through 100.” First parse one line, then check the range. A failed conversion and a valid integer outside the range both need the same message.

```python
try:
    number = int(input())
    print(number * number if 0 <= number <= 100 else "Invalid")
except (EOFError, ValueError):
    print("Invalid")
```

Expected for 7, 0 and abc on separate runs — 49, 0 and Invalid. Ask how the result changes for 101.

“দুটি তালিকাতেই মান বদলাচ্ছে কেন?” `b = a` একই list-এর আরেকটি নাম। তাই `b.append(3)` করলে `a`-তেও ৩ দেখা যাবে। আলাদা বাইরের তালিকার জন্য `b = a.copy()` ব্যবহার করো। ভিতরে আরেকটি list থাকলে সেটিও কি আলাদা হবে?
