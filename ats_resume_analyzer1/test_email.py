import re
tests = [
    "user@example.com",
    "user.name@domain.co.uk",
    "user+tag@gmail.com",
    "john-doe@company.net",
    "email: karthik_h@srmuniv.edu.in",
    "Email - test@example.com",
    "Email :meghad1705@gmil,com"
]

old_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
new_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+[\.,][a-zA-Z]{2,}'

print("Old Pattern:")
for t in tests:
    m = re.search(old_pattern, t)
    print(f"  {t} -> {m.group(0) if m else None}")

print("\nNew Pattern:")
for t in tests:
    m = re.search(new_pattern, t)
    print(f"  {t} -> {m.group(0) if m else None}")
