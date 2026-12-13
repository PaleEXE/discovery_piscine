#!/usr/bin/env python3


def famous_births(names):
    for name, dob in sorted(
        [(val["name"], val["date_of_birth"]) for val in names.values()],
        key=lambda x: x[1],
    ):
        print(f"{name} is a great scientist born in {dob}.")


women_scientists = {
    "ada": {"name": "Ada Lovelace", "date_of_birth": "1815"},
    "cecilia": {"name": "Cecila Payne", "date_of_birth": "1900"},
    "lise": {"name": "Lise Meitner", "date_of_birth": "1878"},
    "grace": {"name": "Grace Hopper", "date_of_birth": "1906"},
}

famous_births(women_scientists)
