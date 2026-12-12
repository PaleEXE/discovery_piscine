#!/usr/bin/env python3


x = int(input("Enter the first number:\n"))
y = int(input("Enter the second number:\n"))

res = x * y

print(f"{x} x {y} = {res}")

print(
    "The result is "
    + ("positive" if res > 0 else "negative")
    + (" and positive" if res == 0 else "")
    + "."
)
