# AI Lead Qualifier

> Cut lead review time by 95% — from 20 minutes per submission to under a minute.

A lightweight web app that takes a lead intake form submission, scores it against a defined ICP rubric using Claude AI, and sends a structured Slack notification with the result and a recommended next step.

Built as a portfolio demonstration of how I approach AI + automation problems: define the criteria first, then automate the consistent part.

---

## Demo

> **[Add Loom video link here once recorded]**

---

## The Problem It Solves

Manual lead triage looks like a small task — until you're reviewing 30+ submissions a month. The real cost isn't the time per lead, it's the inconsistency: different team members apply different criteria, high-fit leads sit next to obvious mismatches, and decisions get lost in Slack threads.

This tool standardises the criteria and automates the scoring — so humans only intervene at the decision point, not the evaluation point.

---

## How It Works

```
Lead submits form
       ↓
Flask webhook receives JSON payload
       ↓
Claude API scores the lead against ICP rubric
       ↓
Structured JSON returned: score, urgency, budget fit, next step
       ↓
Slack notification sent with colour-coded summary
       ↓
Score displayed to the lead in-browser
```

---

## Tech Stack

- **Python 3.11+** — Flask webhook server
- **Claude API** (claude-sonnet-4-6) — ICP scoring and analysis
- **Slack Incoming Webhooks** — real-time team notification
- **HTML/CSS/JS** — no framework, no build step

---

## Setup

**1. Clone and install**

```bash
git clone https://github.com/AimToB/p1-ai-lead-qualifier
cd p1-ai-lead-qualifier
pip install -r requirements.txt
```

**2. Configure environment**

```bash
cp .env.example .env
# Add your ANTHROPIC_API_KEY and SLACK_WEBHOOK_URL
```

**3. Run**

```bash
cd src
python app.py
```

App runs at `http://localhost:5000`

**4. (Optional) Expose locally with ngrok**

```bash
ngrok http 5000
```

Use the ngrok URL as your Typeform webhook endpoint.

---

## Project Structure

```
p1-ai-lead-qualifier/
├── src/
│   ├── app.py          # Flask server + form UI
│   ├── scorer.py       # Claude API integration + rubric
│   └── notifier.py     # Slack block builder + sender
├── .env.example
├── requirements.txt
└── README.md
```

---

## The Design Decision That Matters

The scoring rubric lives in `scorer.py` as a plain-English system prompt — not a config file, not a database entry. This is intentional: when the ICP changes (and it will), you edit one paragraph of plain language, not a schema. Non-technical team members can read and adjust it.

Most lead scoring tools fail because the criteria are vague. The rubric is the product.

---

## Customising the Rubric

Open `src/scorer.py` and edit the `SCORING_RUBRIC` string. Define:

- What industries qualify
- What team sizes fit
- What budget signals matter
- What urgency looks like in language

The Claude model reads your rubric literally — be specific and it performs well.

---

Built by Bshara — [Upwork](https://www.upwork.com/freelancers/~0166bd80e1368a0850) | [LinkedIn](https://www.linkedin.com/in/bshara-zahran/)
