import streamlit as st
import json
import re
import time
import uuid
from google import genai


# ---------------- GEMINI INITIALIZATION ----------------

def get_mcq_client():

    return genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )


# ---------------- MCQ GENERATION ----------------

def generate_mcqs(
    source_text,
    question_count,
    difficulty,
    previous_questions=None,
    variation_id=None,
):

    if not source_text or not source_text.strip():
        return "AI Error: Please provide study material."

    client = get_mcq_client()

    model_name = "gemini-3.5-flash-lite"

    previous_questions = previous_questions or []
    previous_question_text = [
        item.get("question", "") if isinstance(item, dict) else str(item)
        for item in previous_questions
    ]
    previous_question_text = [text for text in previous_question_text if text][-40:]
    variation_id = variation_id or uuid.uuid4().hex
    questions_to_avoid = "\n".join(
        f"- {question}" for question in previous_question_text
    ) or "- None yet"

    prompt = f"""
You are an expert academic MCQ question generator.

Generate exactly {question_count} multiple-choice questions
from the supplied study material.

DIFFICULTY: {difficulty}

STRICT REQUIREMENTS:

1. Generate exactly {question_count} questions.
2. Each question must have exactly four options.
3. Only one option must be correct.
4. Questions must be based on the supplied material.
5. Do not invent unsupported facts.
6. Avoid duplicate questions.
7. Keep questions clear and academically meaningful.
8. Provide a brief explanation for every correct answer.
9. Do not reveal answers outside the JSON structure.
10. Make this quiz a fresh variation. Do not reuse or lightly reword
    any question listed below; vary the concepts and reasoning tested.

PREVIOUS QUESTIONS TO AVOID:
{questions_to_avoid}

Generation variation identifier: {variation_id}

RETURN ONLY VALID JSON.

Use this exact structure:

{{
    "questions": [
        {{
            "question": "Question text",
            "options": [
                "Option A",
                "Option B",
                "Option C",
                "Option D"
            ],
            "correct_answer": 0,
            "explanation": "Explanation of the correct answer"
        }}
    ]
}}

IMPORTANT:
- correct_answer must be an integer from 0 to 3.
- 0 represents Option A.
- 1 represents Option B.
- 2 represents Option C.
- 3 represents Option D.
- Do not include Markdown code fences.
- Do not include text outside the JSON.

STUDY MATERIAL:

{source_text}
"""

    for attempt in range(3):

        try:

            response = client.models.generate_content(
                model=model_name,
                contents=(
                    f"{prompt}\n\nGeneration attempt variant: "
                    f"{variation_id}-{attempt + 1}."
                )
            )

            response_text = response.text

            if not response_text:
                return "AI Error: Empty response from Gemini."

            # Remove accidental Markdown code fences
            cleaned_text = response_text.strip()

            if cleaned_text.startswith("```"):
                cleaned_text = cleaned_text.replace(
                    "```json", "", 1
                ).replace("```", "")

            data = json.loads(cleaned_text.strip())

            questions = data.get("questions")

            if not isinstance(questions, list):
                return "AI Error: Invalid MCQ response structure."

            if len(questions) != question_count:
                return (
                    f"AI Error: Expected {question_count} questions, "
                    f"but received {len(questions)}."
                )

            def normalize_question(text):
                return re.sub(r"\W+", " ", text).strip().casefold()

            previous_stems = {
                normalize_question(text) for text in previous_question_text
            }
            generated_stems = [
                normalize_question(item.get("question", ""))
                for item in questions
                if isinstance(item, dict)
            ]
            has_duplicate = (
                any(stem in previous_stems for stem in generated_stems)
                or len(generated_stems) != len(set(generated_stems))
            )
            if has_duplicate:
                if attempt < 2:
                    continue
                return (
                    "AI Error: Gemini repeated questions from an earlier quiz. "
                    "Please generate again for a fresh set."
                )

            # Validate every question
            for question in questions:

                if not isinstance(question, dict):
                    return "AI Error: Invalid question format."

                options = question.get("options")
                answer = question.get("correct_answer")

                if not isinstance(question.get("question"), str):
                    return "AI Error: Invalid question text."

                if not isinstance(options, list) or len(options) != 4:
                    return "AI Error: Every question must have four options."

                if not all(
                    isinstance(option, str) and option.strip()
                    for option in options
                ):
                    return "AI Error: Invalid answer options."

                if (
                    not isinstance(answer, int)
                    or isinstance(answer, bool)
                    or answer not in range(4)
                ):
                    return "AI Error: Invalid correct answer."

                if not isinstance(question.get("explanation"), str):
                    return "AI Error: Missing explanation."

            return data

        except json.JSONDecodeError:

            return "AI Error: Gemini returned invalid JSON. Please try again."

        except Exception as e:

            error_message = str(e)

            if (
                ("503" in error_message or "UNAVAILABLE" in error_message)
                and attempt < 2
            ):
                time.sleep(2 ** attempt)
                continue

            return f"AI Error: {error_message}"

    return "AI Error: Gemini is temporarily unavailable."
