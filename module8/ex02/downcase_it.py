#!/usr/bin/env python3


import sys

if len(sys.argv) <= 1:
    print("none")
    sys.exit(0)


def downcase_it(inp):
    return inp.lower()


[print(downcase_it(x)) for x in sys.argv[1:]]
