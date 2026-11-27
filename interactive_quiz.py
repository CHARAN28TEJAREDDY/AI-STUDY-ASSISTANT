import json
import re
import uuid

from ai_engine import get_ai_response


QUESTION_TYPES = [
    "fill_blank",
    "true_false",
    "match_following",
    "ordering",
    "assertion_reason",
    "multiple_select",
    "numerical",
    "scenario",
    "short_answer",
]


def extract_json(response):
    """
    Extract JSON from Gemini's response.
    Handles responses with or without markdown fences.
    """

    try:
        return json.loads(response)

    except json.JSONDecodeError:
        match = re.search(
            r"\{.*\}",
            response,
            re.DOTALL
        )

        if match:
            return json.loads(match.group())

        raise ValueError("AI did not return valid JSON.")


def generate_interactive_quiz(
    source_text,
    question_count=10,
    difficulty="Medium",
    exam_mode="Learning Mode",
    selected_types=None,
    previous_questions=None,
    variation_id=None,
    _generation_attempt=0,
):
    """
    Generate different types of questions
    using the supplied study material.
    """

    if not source_text or not source_text.strip():
        return "Please provide study material."

    if selected_types is None:
        selected_types = QUESTION_TYPES

    previous_questions = previous_questions or []
    previous_question_text = [
        item.get("question", "") if isinstance(item, dict) else str(item)
        for item in previous_questions
    ]
    previous_question_text = [text for text in previous_question_text if text][-40:]
    questions_to_avoid = "\n".join(
        f"- {question}" for question in previous_question_text
    ) or "- None yet"
    variation_id = variation_id or uuid.uuid4().hex

    question_types_text = ", ".join(selected_types)

    prompt = f"""
You are an expert educational assessment designer.

Create an interactive quiz using ONLY the supplied study material.

STUDY MATERIAL:
{source_text[:18000]}

QUIZ SETTINGS:

Number of questions: {question_count}
Difficulty: {difficulty}
Exam mode: {exam_mode}

Allowed question types:
{question_types_text}

IMPORTANT RULES:

1. Generate exactly {question_count} questions.
2. Use different question formats.
3. Avoid generating only conventional MCQs.
4. Every answer must be supported by the study material.
5. Do not introduce unrelated syllabus topics.
6. Increase reasoning and application difficulty when required.
7. If a question type cannot be supported by the material,
   use another suitable type.
8. Every question must have a correct answer.
9. Include a clear explanation.
10. Do not reveal answers inside the question.
11. Make this quiz a fresh variation. Do not reuse or lightly reword
    any question listed below; vary the concepts and reasoning tested.

PREVIOUS QUESTIONS TO AVOID:
{questions_to_avoid}

Generation variation identifier: {variation_id}

COMPETITIVE AND COMPETENCY FORMATS:

For Competitive Mode:
- Use examination-style reasoning.
- Include assertion and reason.
- Include multiple-correct questions.
- Include numerical problems where supported.
- Include statement-based and application questions.

For Advanced Mode:
- Use challenging reasoning.
- Include practical scenarios.
- Include problem-solving questions.
- Include analytical questions.

For Learning Mode:
- Focus on understanding.
- Use simpler questions.
- Include recall and relationship-based questions.

Return ONLY valid JSON.

Use this structure:

{{
  "questions": [
    {{
      "type": "fill_blank",
      "question": "Complete the statement...",
      "data": {{
        "sentence": "The capital of France is ____."
      }},
      "correct_answer": ["Paris"],
      "explanation": "Paris is the capital of France."
    }},
    {{
      "type": "true_false",
      "question": "The statement is correct.",
      "data": {{}},
      "correct_answer": true,
      "explanation": "Explanation..."
    }},
    {{
      "type": "match_following",
      "question": "Match the following.",
      "data": {{
        "left": ["A", "B", "C"],
        "right": ["Option 1", "Option 2", "Option 3"]
      }},
      "correct_answer": {{
        "A": "Option 2",
        "B": "Option 1",
        "C": "Option 3"
      }},
      "explanation": "Explanation..."
    }},
    {{
      "type": "ordering",
      "question": "Arrange these steps in the correct order.",
      "data": {{
        "items": ["Step A", "Step B", "Step C"]
      }},
      "correct_answer": ["Step B", "Step A", "Step C"],
      "explanation": "Explanation..."
    }},
    {{
      "type": "assertion_reason",
      "question": "Evaluate the assertion and reason.",
      "data": {{
        "assertion": "Assertion statement",
        "reason": "Reason statement",
        "options": [
          "Both are true and reason correctly explains assertion",
          "Both are true but reason does not explain assertion",
          "Assertion is true but reason is false",
          "Assertion is false but reason is true"
        ]
      }},
      "correct_answer": 0,
      "explanation": "Explanation..."
    }},
    {{
      "type": "multiple_select",
      "question": "Select all correct answers.",
      "data": {{
        "options": ["Option A", "Option B", "Option C", "Option D"]
      }},
      "correct_answer": [0, 2],
      "explanation": "Explanation..."
    }},
    {{
      "type": "numerical",
      "question": "Calculate the answer.",
      "data": {{
        "unit": "m/s",
        "tolerance": 0.01
      }},
      "correct_answer": 25,
      "explanation": "Calculation..."
    }},
    {{
      "type": "scenario",
      "question": "A practical situation is described...",
      "data": {{
        "options": ["Option A", "Option B", "Option C", "Option D"]
      }},
      "correct_answer": 1,
      "explanation": "Explanation..."
    }},
    {{
      "type": "short_answer",
      "question": "Explain the concept briefly.",
      "data": {{}},
      "correct_answer": ["Expected answer"],
      "explanation": "Explanation..."
    }}
  ]
}}
"""

    try:

        response = get_ai_response([
            {
                "role": "user",
                "content": prompt
            }
        ])

        result = extract_json(response)

        questions = result.get("questions", [])

        if len(questions) != question_count:
            return (
                f"AI generated {len(questions)} questions "
                f"instead of {question_count}. Please try again."
            )

        previous_stems = {
            re.sub(r"\W+", " ", text).strip().casefold()
            for text in previous_question_text
        }
        generated_stems = [
            re.sub(r"\W+", " ", question.get("question", ""))
            .strip()
            .casefold()
            for question in questions
            if isinstance(question, dict)
        ]
        if (
            any(stem in previous_stems for stem in generated_stems)
            or len(generated_stems) != len(set(generated_stems))
        ):
            if _generation_attempt < 2:
                return generate_interactive_quiz(
                    source_text=source_text,
                    question_count=question_count,
                    difficulty=difficulty,
                    exam_mode=exam_mode,
                    selected_types=selected_types,
                    previous_questions=previous_questions + questions,
                    variation_id=uuid.uuid4().hex,
                    _generation_attempt=_generation_attempt + 1,
                )
            return (
                "Quiz Generation Error: Gemini repeated questions from an "
                "earlier quiz. Please generate again for a fresh set."
            )

        validated_questions = []

        for question in questions:

            question_type = question.get("type")

            if question_type not in QUESTION_TYPES:
                continue

            if not question.get("question"):
                continue

            if "correct_answer" not in question:
                continue

            if not question.get("explanation"):
                continue

            if not isinstance(question.get("data"), dict):
                continue

            validated_questions.append(question)

        if len(validated_questions) != question_count:
            return "Some generated questions had invalid formats. Please try again."

        return {
            "questions": validated_questions
        }

    except Exception as error:
        return f"Quiz Generation Error: {error}"


def check_answer(question, user_answer):
    """
    Validate a user's answer according to question type.
    """

    question_type = question["type"]
    correct_answer = question["correct_answer"]

    if question_type == "fill_blank":

        accepted = [
            str(answer).strip().lower()
            for answer in correct_answer
        ]

        return str(user_answer).strip().lower() in accepted

    elif question_type == "true_false":

        return user_answer == correct_answer

    elif question_type == "match_following":

        return user_answer == correct_answer

    elif question_type == "ordering":

        return user_answer == correct_answer

    elif question_type in [
        "assertion_reason",
        "scenario"
    ]:

        return user_answer == correct_answer

    elif question_type == "multiple_select":

        return sorted(user_answer) == sorted(correct_answer)

    elif question_type == "numerical":

        tolerance = question.get("data", {}).get(
            "tolerance", 0
        )

        try:
            return abs(
                float(user_answer) - float(correct_answer)
            ) <= tolerance

        except (ValueError, TypeError):
            return False

    elif question_type == "short_answer":

        accepted = [
            str(answer).strip().lower()
            for answer in correct_answer
        ]

        return str(user_answer).strip().lower() in accepted

    return False
