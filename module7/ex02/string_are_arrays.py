#!/usr/bin/env python3


import sys


print("none" if len(sys.argv) != 2 else "z" * x if (x := sys.argv[1].count("z")) > 0 else "none")
