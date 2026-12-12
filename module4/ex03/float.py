#!/usr/bin/env python3


x = float(input("Give me a number: "))

print(f"This number is a {'decimal' if (x * 10) % 10 else 'integer'}.")
