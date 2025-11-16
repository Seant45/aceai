from flask import Flask, render_template, request, session, redirect, url_for
from openai import OpenAI
from dotenv import load_dotenv
import os
import re

# Load environment variables
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")

# Roles mapping
ROLES = {
    "swe": "Software Engineer Intern",
    "backend": "Backend Developer",
    "data": "Data Analyst",
    "ml": "Machine Learning Intern"
}


# ---------------------------
# REAL OPENAI CALL
# ---------------------------
def ask_openai(prompt):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=1.2,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as e:
        print("OpenAI error:", e)
        return None


# ---------------------------
# ROUTES
# ---------------------------

@app.route("/")
def home():
    return render_template("home.html", roles=ROLES)


@app.route("/question", methods=["POST"])
def question():
    role_key = request.form.get("role") or session.get("current_role", "swe")
    if role_key not in ROLES:
        role_key = "swe"
    role_name = ROLES[role_key]

    session["current_role"] = role_key

    prompt = f"""
Generate ONE NEW interview question for a {role_name} role.
This question must be different every time.
Randomize:
- topic
- difficulty
- structure
- style (technical, behavioral, scenario, debugging, system design)
Keep the question short, realistic, and challenging.
"""

    ai_q = ask_openai(prompt)
    if not ai_q:
        ai_q = "⚠️ OpenAI error — could not fetch a question. Try again."

    session["last_question"] = ai_q

    return render_template("interview.html", question=ai_q, role_name=role_name)


@app.route("/feedback", methods=["POST"])
def feedback():
    answer = request.form["answer"]
    role_key = session.get("current_role", "swe")
    role_name = ROLES.get(role_key, "Software Engineer Intern")
    question_text = session.get("last_question", "")

    prompt = f"""
You are a senior FAANG interviewer who gives brutally honest evaluations.

STRICT SCORING POLICY:
- If the candidate says "idk", "I don't know", "not sure",
  gives a one-word answer, or provides a low-effort response:
  → SCORE = 1 or 2. No exceptions.

Score definitions:
1–2: extremely weak, no understanding shown
3–4: major gaps, barely acceptable
5–6: average, shallow but somewhat correct
7–8: strong, above-average, clear reasoning
9: exceptional clarity and depth
10: world-class — almost never given

Tone:
- blunt
- strict
- honest
- no sugarcoating
- professional
- never rude or personal

Evaluate this answer for a {role_name} position.

Question:
{question_text}

Candidate answer:
{answer}

Provide:

1. Score (1–10)
2. What was good
3. What was weak or missing
4. What a strong candidate would have said
5. Rewrite a top-tier version
"""

    ai_fb = ask_openai(prompt)
    if not ai_fb:
        ai_fb = "⚠️ OpenAI error — could not evaluate answer. Try again."

    # Try to extract a numeric score from the feedback text
    score = None
    m = re.search(r"\b(10|[0-9])\b", ai_fb)
    if m:
        try:
            score = int(m.group(1))
        except ValueError:
            score = None

    scores = session.get("scores", [])
    if score is not None:
        scores.append(score)
        session["scores"] = scores

    session["last_feedback"] = ai_fb
    session["last_role_name"] = role_name
    session["last_answer"] = answer
    session["questions_answered"] = session.get("questions_answered", 0) + 1

    return render_template(
        "feedback.html",
        question=question_text,
        answer=answer,
        feedback=ai_fb,
        score=score,
        role_name=role_name,
    )


@app.route("/dashboard")
def dashboard():
    scores = session.get("scores", [])
    total = len(scores)
    avg = round(sum(scores) / total, 2) if total else None
    best = max(scores) if scores else None

    last_feedback = session.get("last_feedback")
    last_role = session.get("last_role_name")
    last_answer = session.get("last_answer")
    last_question = session.get("last_question")

    return render_template(
        "dashboard.html",
        scores=scores,
        total=total,
        avg=avg,
        best=best,
        last_feedback=last_feedback,
        last_role=last_role,
        last_answer=last_answer,
        last_question=last_question,
    )


if __name__ == "__main__":
    app.run(debug=True)
