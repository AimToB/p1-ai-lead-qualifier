import os
import requests

PRIORITY_EMOJI = {"high": "🔴", "medium": "🟡", "low": "⚪"}
BUDGET_EMOJI = {"yes": "✅", "likely": "🟢", "unclear": "🟡", "no": "❌"}


def _build_slack_blocks(form_data: dict, score: dict) -> list:
    name = form_data.get("name", "Unknown")
    company = form_data.get("company", "Unknown")
    email = form_data.get("email", "—")

    urgency_tag = PRIORITY_EMOJI.get(score["urgency"], "⚪") + f" {score['urgency'].upper()}"
    budget_tag = BUDGET_EMOJI.get(score["budget_fit"], "🟡") + f" Budget: {score['budget_fit']}"
    icp = score["icp_score"]
    bar = "█" * icp + "░" * (10 - icp)

    flags_text = (
        "\n".join(f"• {f}" for f in score["flags"]) if score["flags"] else "None"
    )

    return [
        {"type": "header", "text": {"type": "plain_text", "text": "New Lead Submission"}},
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Name:*\n{name}"},
                {"type": "mrkdwn", "text": f"*Company:*\n{company}"},
                {"type": "mrkdwn", "text": f"*Email:*\n{email}"},
                {"type": "mrkdwn", "text": f"*Industry:*\n{score['industry']}"},
            ],
        },
        {"type": "divider"},
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*ICP Score:* `{icp}/10`  {bar}\n{urgency_tag}   {budget_tag}",
            },
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*Top Pain Point:*\n{score['top_pain_point']}",
            },
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*Recommended Next Step:*\n{score['recommended_next_step']}",
            },
        },
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"*Flags:*\n{flags_text}"},
        },
        {"type": "divider"},
        {
            "type": "context",
            "elements": [
                {"type": "mrkdwn", "text": "Scored by AI Lead Qualifier · Claude API"}
            ],
        },
    ]


def send_slack_notification(form_data: dict, score: dict) -> bool:
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook_url:
        print("[notifier] SLACK_WEBHOOK_URL not set — skipping Slack notification.")
        return False

    payload = {"blocks": _build_slack_blocks(form_data, score)}
    response = requests.post(webhook_url, json=payload, timeout=10)
    return response.status_code == 200
