#!/usr/bin/env python3


x = input("Give me the first number: ")
y = input("Give me the second number: ")
print("Thank you!")

ops = ["+", "-", "/", "*"]

for op in ops: 
    print(f"{x} {op} {y} = {int(eval(f'{x}{op}{y}'))}")
