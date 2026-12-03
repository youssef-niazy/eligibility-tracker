import sys

from eligibility import check
from extract import extract_voted

with open(sys.argv[1], encoding="utf-8") as f:
    posting, uncertain = extract_voted(f.read())

result = check(posting, uncertain)
print(f"\n{posting.company}: {posting.role}")
print(f"Verdict: {result.verdict}")
for b in result.blockers:
    print(f"  ✗ {b}")
for w in result.warnings:
    print(f"  ? {w}")