#!/usr/bin/env python3


import sys


print(("Good job!" if sys.argv[1] == input("What was the parameter? ") else "Nope, sorry...") if len(sys.argv) == 2 else "none")
