import json
import anthropic

SCORING_RUBRIC = """
You are a B2B lead qualification specialist for a consultancy that helps SMBs
automate their workflows and business processes.

Score the following lead submission strictly against this Ideal Customer Profile (ICP):

ICP CRITERIA:
- Business type: Service-based SMB (agency, clinic, coach, consultant, real estate, e-commerce)
- Team size: 2–50 employees
- Pain signal: Time-consuming manual/repetitive work, broken workflows, or scaling friction
- Budget signal: Willing to invest in solutions (not just looking for free tools)
- Urgency: Has a real deadline, growth pressure, or pain that costs them money now

Respond ONLY with a valid JSON object in this exact shape:
{
  "icp_score": <integer 1–10>,
  "budget_fit": <"yes" | "likely" | "unclear" | "no">,
  "urgency": <"high" | "medium" | "low">,
  "industry": "<detected industry>",
  "top_pain_point": "<one sentence summary of their core problem>",
  "recommended_next_step": "<one concrete action for the sales rep to take>",
  "flags": ["<any concern or disqualifier, or empty array>"]
}

Scoring guide:
- 8–10: Clear ICP fit, explicit pain, budget mentioned or implied, urgency present
- 5–7: Partial fit — missing one or two signals
- 1–4: Poor fit — wrong size, no pain articulated, or just shopping around
"""


def score_lead(form_data: dict) -> dict:
    client = anthropic.Anthropic()
    lead_text = "\n".join(f"{k}: {v}" for k, v in form_data.items())

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": f"{SCORING_RUBRIC}\n\nLEAD SUBMISSION:\n{lead_text}",
            }
        ],
    )

    raw = message.content[0].text.strip()
    # Strip markdown code fences if Claude wraps the JSON
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    return json.loads(raw)
