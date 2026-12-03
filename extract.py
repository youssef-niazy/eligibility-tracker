import sys
from typing import Literal, Optional

from anthropic import Anthropic
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()  # loads ANTHROPIC_API_KEY from .env
client = Anthropic()


class Posting(BaseModel):
    company: str
    role: str
    location: str
    degree_levels: list[Literal["BA", "BS", "MS", "PhD"]] = Field(
        description="Degree levels the posting accepts. Empty list if not stated.")
    earliest_grad: Optional[str] = Field(
        description="Earliest allowed graduation date as YYYY-MM, or null if not stated.")
    latest_grad: Optional[str] = Field(
        description="Latest allowed graduation date as YYYY-MM, or null if not stated.")
    year_requirement: Optional[str] = Field(
        description="Any year-in-school rule as written, e.g. 'penultimate year', or null.")
    field_of_study: Optional[str] = Field(
        description="Required major or type of degree as written, e.g. 'quantitative degree', or null.")
    min_gpa: Optional[float] = Field(
        description="Minimum GPA required, e.g. 3.0, or null if not stated.")
    no_sponsorship: bool = Field(
        description=("True if candidates must be able to work without visa sponsorship. "
                     "This includes wording like 'will not sponsor', 'no sponsorship', "
                     "'must be authorized to work without sponsorship now or in the future', "
                     "or 'ability to work in the United States without sponsorship'."))
    must_return_to_school: bool = Field(
        description="True only if candidates must be returning to school after the internship.")
    required_skills: list[str] = Field(
        description="Skills listed as minimum requirements. Empty list if none.")
    requires_us_citizenship: bool = Field(
        description="True only if the posting says U.S. citizenship is required.")
    requires_clearance: bool = Field(
        description="True only if a security clearance is required.")
    deadline: Optional[str] = Field(description="Application deadline as YYYY-MM-DD, or null.")
    pay: Optional[str] = Field(description="Pay as written, or null.")


PROMPT = """Extract the hiring requirements from this internship posting.
Use only what the posting states. If something is not stated, use null,
false or an empty list. Never guess.

Graduation dates:
- If the posting gives several graduation terms or a range, earliest_grad is
  the first and latest_grad is the last. "December 2027 or spring/summer 2028"
  means earliest 2027-12 and latest 2028-08.
- Convert seasons to months: spring = 05, summer = 08, fall/winter = 12.
- "Graduating in 2028 or later" means earliest 2028-01 and latest null.
Degree levels:
- "B.A." means BA and "B.S." means BS. "Bachelor's" or "undergraduate"
  with no type means both BA and BS.
- "Master's" means MS. "PhD" or "doctoral" means PhD.
- List every level the posting accepts.
<posting>
{posting}
</posting>"""


def extract(posting_text: str) -> Posting:
    response = client.messages.parse(
        model="claude-haiku-5-5",
        max_tokens=4096,
        messages=[{"role": "user", "content": PROMPT.format(posting=posting_text)}],
        output_format=Posting,
    )
    print(f"Model: {response.model} | Tokens in: {response.usage.input_tokens}, out: {response.usage.output_tokens}", file=sys.stderr)
    return response.parsed_output


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(extract(f.read()).model_dump_json(indent=2))