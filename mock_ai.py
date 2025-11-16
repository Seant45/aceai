import random

def generate_question(role):
    questions = {
        "swe": [
            "Explain the difference between a stack and a queue.",
            "Describe a time you solved a difficult bug.",
            "How does a hash table work?",
        ],
        "backend": [
            "Explain how REST APIs work.",
            "What is database indexing and why is it important?",
            "Describe a time you improved backend performance.",
        ],
        "data": [
            "What is the difference between correlation and causation?",
            "Explain how you would clean a messy dataset.",
            "What is a p-value?",
        ],
        "ml": [
            "Explain overfitting and how to prevent it.",
            "How does gradient descent work?",
            "Describe a real-world ML project you’d improve.",
        ]
    }

    return random.choice(questions.get(role, ["Tell me about yourself."]))


def evaluate_answer(answer):
    strengths = [
        "Clear explanation",
        "Good structure",
        "Shows technical understanding",
        "Relevant examples",
        "Professional tone"
    ]

    weaknesses = [
        "Could include more detail",
        "Missing an example",
        "Lacks depth in key areas",
        "Answer needs more clarity",
        "Technical explanation was brief"
    ]

    improved = (
        "A stronger answer would include a clear definition, a real example, "
        "and a short explanation of your decision process."
    )

    return f"""
Score: {random.randint(6, 10)}/10

Strengths:
- {random.choice(strengths)}

Weaknesses:
- {random.choice(weaknesses)}

Improved Example Answer:
{improved}
"""
