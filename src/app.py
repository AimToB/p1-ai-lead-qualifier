import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

from flask import Flask, jsonify, render_template_string, request

from scorer import score_lead
from notifier import send_slack_notification

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret")

FORM_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI Lead Qualifier</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      background: #0f0f0f; color: #e8e8e8; min-height: 100vh;
      display: flex; align-items: center; justify-content: center; padding: 2rem;
    }
    .card {
      background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 12px;
      padding: 2.5rem; width: 100%; max-width: 560px;
    }
    .logo { font-size: 0.8rem; color: #666; letter-spacing: 0.15em; text-transform: uppercase; margin-bottom: 0.5rem; }
    h1 { font-size: 1.5rem; font-weight: 700; margin-bottom: 0.4rem; }
    .sub { color: #999; font-size: 0.9rem; margin-bottom: 2rem; }
    label { display: block; font-size: 0.8rem; font-weight: 600; color: #aaa;
            text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.4rem; }
    input, textarea, select {
      width: 100%; background: #111; border: 1px solid #333; border-radius: 8px;
      color: #e8e8e8; font-size: 0.95rem; padding: 0.7rem 0.9rem;
      margin-bottom: 1.2rem; outline: none; transition: border-color 0.2s;
    }
    input:focus, textarea:focus, select:focus { border-color: #555; }
    textarea { resize: vertical; min-height: 100px; }
    select option { background: #1a1a1a; }
    button {
      width: 100%; background: #fff; color: #000; border: none; border-radius: 8px;
      font-size: 1rem; font-weight: 700; padding: 0.85rem; cursor: pointer;
      transition: opacity 0.2s;
    }
    button:hover { opacity: 0.88; }
    button:disabled { opacity: 0.4; cursor: not-allowed; }
    #result { margin-top: 1.5rem; display: none; }
    .score-block { background: #111; border: 1px solid #2a2a2a; border-radius: 8px; padding: 1.2rem; }
    .score-row { display: flex; justify-content: space-between; align-items: center;
                 padding: 0.4rem 0; border-bottom: 1px solid #222; font-size: 0.9rem; }
    .score-row:last-child { border-bottom: none; }
    .score-label { color: #888; }
    .score-val { font-weight: 600; }
    .icp-bar { height: 6px; background: #222; border-radius: 3px; margin-top: 0.8rem; overflow: hidden; }
    .icp-fill { height: 100%; border-radius: 3px; background: linear-gradient(90deg, #4ade80, #22d3ee); transition: width 0.6s; }
    .next-step { margin-top: 1rem; font-size: 0.88rem; color: #aaa; line-height: 1.5; }
    .flags { margin-top: 0.6rem; font-size: 0.82rem; color: #f87171; }
    .tag { display: inline-block; padding: 0.2rem 0.6rem; border-radius: 4px;
           font-size: 0.75rem; font-weight: 700; margin-left: 0.4rem; }
    .tag-high { background: #3f0f0f; color: #f87171; }
    .tag-medium { background: #3f2f00; color: #fbbf24; }
    .tag-low { background: #1f1f1f; color: #9ca3af; }
    .tag-yes { background: #0f3f1f; color: #4ade80; }
    .tag-likely { background: #1f3f1f; color: #86efac; }
    .tag-unclear { background: #3f3f0f; color: #fbbf24; }
    .tag-no { background: #3f0f0f; color: #f87171; }
  </style>
</head>
<body>
  <div class="card">
    <div class="logo">AI Lead Qualifier</div>
    <h1>Tell us about your business</h1>
    <p class="sub">Answer 5 questions — get an instant fit score, no sales pitch.</p>

    <form id="leadForm">
      <label>Full Name</label>
      <input type="text" name="name" placeholder="Jane Smith" required />

      <label>Company</label>
      <input type="text" name="company" placeholder="Acme Agency" required />

      <label>Email</label>
      <input type="email" name="email" placeholder="jane@acme.co" required />

      <label>Team Size</label>
      <select name="team_size" required>
        <option value="" disabled selected>Select range</option>
        <option>Just me</option>
        <option>2–5</option>
        <option>6–15</option>
        <option>16–50</option>
        <option>50+</option>
      </select>

      <label>What's your biggest operational headache right now?</label>
      <textarea name="pain_point" placeholder="e.g. We manually copy client data between 3 systems every day and it's eating 10 hours a week..." required></textarea>

      <label>What's your rough budget for solving this?</label>
      <select name="budget" required>
        <option value="" disabled selected>Select range</option>
        <option>Under $2,000</option>
        <option>$2,000–$5,000</option>
        <option>$5,000–$15,000</option>
        <option>$15,000+</option>
        <option>Not sure yet</option>
      </select>

      <button type="submit" id="submitBtn">Score My Fit →</button>
    </form>

    <div id="result">
      <div class="score-block" id="scoreBlock"></div>
    </div>
  </div>

  <script>
    document.getElementById('leadForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = document.getElementById('submitBtn');
      btn.disabled = true;
      btn.textContent = 'Scoring…';

      const form = e.target;
      const data = Object.fromEntries(new FormData(form).entries());

      try {
        const res = await fetch('/score', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(data),
        });
        const { score } = await res.json();
        renderScore(score);
      } catch {
        btn.disabled = false;
        btn.textContent = 'Score My Fit →';
        alert('Something went wrong — please try again.');
      }
    });

    function renderScore(s) {
      const urgencyClass = { high: 'tag-high', medium: 'tag-medium', low: 'tag-low' };
      const budgetClass  = { yes: 'tag-yes', likely: 'tag-likely', unclear: 'tag-unclear', no: 'tag-no' };
      const pct = (s.icp_score / 10) * 100;

      const flags = s.flags && s.flags.length
        ? `<div class="flags">⚠ ${s.flags.join(' · ')}</div>` : '';

      document.getElementById('scoreBlock').innerHTML = `
        <div class="score-row">
          <span class="score-label">ICP Score</span>
          <span class="score-val">${s.icp_score} / 10</span>
        </div>
        <div class="icp-bar"><div class="icp-fill" style="width:${pct}%"></div></div>
        <div class="score-row" style="margin-top:0.8rem">
          <span class="score-label">Urgency</span>
          <span class="score-val"><span class="tag ${urgencyClass[s.urgency] || ''}">${s.urgency}</span></span>
        </div>
        <div class="score-row">
          <span class="score-label">Budget Fit</span>
          <span class="score-val"><span class="tag ${budgetClass[s.budget_fit] || ''}">${s.budget_fit}</span></span>
        </div>
        <div class="score-row">
          <span class="score-label">Industry</span>
          <span class="score-val">${s.industry}</span>
        </div>
        <div class="next-step"><strong>Pain point identified:</strong> ${s.top_pain_point}</div>
        <div class="next-step" style="margin-top:0.5rem"><strong>Next step:</strong> ${s.recommended_next_step}</div>
        ${flags}
      `;

      document.getElementById('result').style.display = 'block';
      document.getElementById('submitBtn').textContent = 'Submitted ✓';
    }
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(FORM_HTML)


@app.route("/score", methods=["POST"])
def score():
    form_data = request.get_json(force=True)
    result = score_lead(form_data)
    send_slack_notification(form_data, result)
    return jsonify({"score": result})


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(debug=True, port=port)
