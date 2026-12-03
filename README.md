# Internship Eligibility Tracker

A web app that reads an internship posting with AI and tells you, with reasons, whether you're actually eligible to apply, then tracks your applications.

**Live demo:** https://eligibility-tracker.onrender.com
Access code: `enjoythestay16` · The free server sleeps when idle, so the first load can take about a minute.

![Screenshot of a checked posting](docs/screenshot.png)

## Why I built it

While applying for internships as a sophomore, I kept running into postings I couldn't apply to: PhD-only roles, graduation windows that excluded my year, and citizenship requirements buried halfway down the page. I once applied to a PhD-only role by mistake. This app reads the fine print for me.

## How it works

1. **Paste a posting.** Select all on any job page and paste it in, menus and footers included.
2. **The AI reads.** The Claude API (Haiku 5.5) extracts the hiring requirements into structured data: degree level, graduation window, citizenship, clearance, visa sponsorship, minimum GPA, major and pay.
3. **The code decides.** Plain Python rules compare those facts against my profile and return **Eligible**, **Not eligible** or **Check manually**, with the reason for each.
4. **Track it.** Save postings to a tracker and update each one's status as it moves through the process.

## Design decisions

- **AI reads, code decides.** The model handles messy text, which it's good at. The yes/no decision is made by deterministic code, so it's predictable and testable. Requirements that need human judgment, like whether Computer Science counts as a "quantitative degree," are flagged for review instead of guessed.
- **Majority voting.** Each posting is extracted three times in parallel, and every decision field takes the majority answer. If the runs disagree, the app says so and asks for a manual check rather than hiding its uncertainty.
- **Structured output.** Extraction uses a Pydantic schema with Claude's structured outputs, so results always arrive in the expected shape.
- **Guardrails.** Input length limits stop empty or oversized pastes from wasting API calls, an access code protects the live demo, and the API key has a spending cap.
- **Security basics.** Database queries use parameterized statements (no SQL injection), and React renders posting text as plain text (no XSS).

## Testing

I tested the extractor on real postings from Stripe, LinkedIn, Meta and Thrivent, checking every field against the original text. All four verdicts were correct after fixing three issues the tests uncovered:

| Issue found | Fix |
|---|---|
| A graduation range ("December 2027 or spring/summer 2028") lost its end date | Added explicit rules for ranges and seasons |
| "B.A." and "undergraduate" weren't recognized as degree levels | Expanded the schema and degree rules |
| The sponsorship field changed between runs on the same posting | Clarified common phrasings, then added majority voting |

## Tech stack

Python · FastAPI · Claude API · Pydantic · SQLite · React · Vite · Render

## Run it locally

Requires Python and Node.js.

```bash
git clone https://github.com/youssef-niazy/eligibility-tracker.git
cd eligibility-tracker
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file:

```
ANTHROPIC_API_KEY=your-key-here
```

Build the frontend and start the server:

```bash
cd frontend
npm install
npm run build
cd ..
python -m uvicorn app:app --reload
```

Open http://127.0.0.1:8000. Edit the profile at the top of `eligibility.py` to match your own situation.

## What's next

- Paste a link instead of the full text, with paste as a fallback
- An automated accuracy test suite run against a larger set of labeled postings
- User accounts so each person can store their own profile and tracker
