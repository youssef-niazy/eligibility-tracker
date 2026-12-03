from dataclasses import dataclass

from extract import Posting

# Your profile. Edit these if anything changes.
MY_GRAD = "2029-05"           # expected graduation, YYYY-MM
MY_DEGREE = "BS"
MY_MAJOR = "Computer Science"
MY_GPA = 3.20
US_CITIZEN = False            # permanent resident
NEEDS_SPONSORSHIP = False         # permanent residents never need it
RETURNING_TO_SCHOOL = True


@dataclass
class Result:
    verdict: str              # "Eligible", "Not eligible" or "Check manually"
    blockers: list[str]       # reasons you can't apply
    warnings: list[str]       # things a human should double-check


def check(p: Posting, uncertain: list[str] = []) -> Result:
    blockers, warnings = [], []

    # Degree level
    if p.degree_levels and MY_DEGREE not in p.degree_levels:
        blockers.append(f"Requires {'/'.join(p.degree_levels)}; you are a {MY_DEGREE} student")

    # Citizenship and clearance
    if p.requires_us_citizenship and not US_CITIZEN:
        blockers.append("Requires U.S. citizenship")
    if p.requires_clearance and not US_CITIZEN:
        blockers.append("Requires a security clearance, which needs U.S. citizenship")

    # GPA
    if p.min_gpa and MY_GPA < p.min_gpa:
        blockers.append(f"Requires GPA {p.min_gpa}; yours is {MY_GPA}")

    # Sponsorship and school status
    if p.no_sponsorship and NEEDS_SPONSORSHIP:
        blockers.append("Does not offer visa sponsorship")
    if p.must_return_to_school and not RETURNING_TO_SCHOOL:
        blockers.append("Must be returning to school after the internship")

    # Graduation window (YYYY-MM strings compare correctly as text)
    if p.latest_grad and MY_GRAD > p.latest_grad:
        blockers.append(f"Must graduate by {p.latest_grad}; you graduate {MY_GRAD}")
    if p.earliest_grad and MY_GRAD < p.earliest_grad:
        blockers.append(f"Must graduate {p.earliest_grad} or later; you graduate {MY_GRAD}")

    # Things code can't judge reliably
    if p.year_requirement:
        warnings.append(f"Year requirement: {p.year_requirement}")
    if p.field_of_study:
        if MY_MAJOR.lower() in p.field_of_study.lower():
            pass  # your major is named outright, so no warning needed
        else:
            warnings.append(f"Major requirement: {p.field_of_study} (yours: {MY_MAJOR})")
            
    for field in uncertain:
        warnings.append(f"Unsure: the AI gave different answers for '{field}'")

    if blockers:
        verdict = "Not eligible"
    elif warnings:
        verdict = "Check manually"
    else:
        verdict = "Eligible"
    return Result(verdict, blockers, warnings)