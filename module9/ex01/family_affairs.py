#!/usr/bin/env python3


def find_the_redheads(names):
    return [first for first, last in names.items() if last == "red"]


dupont_family = {
    "florian": "red",
    "marie": "blond",
    "virginie": "brunette",
    "david": "red",
    "franck": "red",
}

print(find_the_redheads(dupont_family))
