import sys
import os

# Ensure we can import from sibling directories
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from matcher.match_engine import match_score

# Test with a bad resume
bad_resume = """
I is a sofware devoloper with 5 yeers expirience in Python and Django.
My github is https://github.com/karthik
I is very good at grammer and speling.
"""

jd = """
Looking for a Software Developer with experience in Python and Django.
"""

print("Running match score with bad grammar/spelling...")
result = match_score(bad_resume, jd)

print(f"Final Score: {result['score']}")
print(f"Grammar Errors Found: {result.get('grammar_errors', 0)}")
print("Grammar/Spelling Suggestions:")
for sugg in result.get('suggestions', []):
    if "Found" in sugg or "Check" in sugg:
        print(f"- {sugg}")

