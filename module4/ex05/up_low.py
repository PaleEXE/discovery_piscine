#!/usr/bin/env python3


print("".join(list(map(lambda x: x.upper() if x.islower() else x.lower(), input()))))
