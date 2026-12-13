#!/usr/bin/env python3


import sys


def shrink(s):
    print(s[:8])


def enlarge(s):
    print(s.ljust(8, "Z"))


def main():
    args = sys.argv[1:]

    if not args:
        print("none")
        return

    for arg in args:
        if len(arg) > 8:
            shrink(arg)
        elif len(arg) < 8:
            enlarge(arg)
        else:
            print(arg)


main()
