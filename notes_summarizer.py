import streamlit as st
import time
from pypdf import PdfReader
from io import BytesIO
from google import genai
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from xml.sax.saxutils import escape


# ---------------- GEMINI NOTES GENERATION ----------------

def generate_notes(source_text, note_type):

    client = genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )

    model_name = "gemini-3.5-flash-lite"

    prompt = f"""
You are an expert academic notes-making assistant.

Create high-quality study notes from the following material.

NOTE STYLE: {note_type}

Follow this structure:

# 1. Overview
Give a simple introduction to the topic.

# 2. Simple Summary
Explain the complete topic in easy language.

# 3. Exam-Oriented Notes
Provide important explanations suitable for examination preparation.

# 4. Important Definitions
List important technical terms and their definitions.

# 5. Key Points
List the most important points students should remember.

# 6. Important Formulas
Include all relevant formulas, explain their symbols,
and mention units wherever applicable.
If there are no formulas, say so.

# 7. Quick Revision
Give a short revision section.

IMPORTANT:
- Do not invent facts or formulas.
- Preserve important technical information.
- Use clear headings and bullet points.
- Explain difficult concepts simply.
- Do not unnecessarily repeat information.

SOURCE MATERIAL:

{source_text}
"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt
            )

            return response.text or "Gemini returned an empty response."

        except Exception as e:

            error_message = str(e)

            if (
                ("503" in error_message or "UNAVAILABLE" in error_message)
                and attempt < 2
            ):
                time.sleep(2 ** attempt)
                continue

            return f"AI Error: {error_message}"


# ---------------- PDF TEXT EXTRACTION ----------------

def extract_pdf_text(uploaded_file):

    pdf_document = PdfReader(uploaded_file)

    extracted_text = ""

    for page in pdf_document.pages:
        extracted_text += page.extract_text() or ""
        extracted_text += "\n"

    return extracted_text.strip()

# ---------------- PDF SUMMARY GENERATION ----------------

def create_summary_pdf(summary):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=18,
        leading=24,
        spaceAfter=18
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=18,
        spaceBefore=12,
        spaceAfter=7
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=14,
        spaceAfter=6
    )

    story = []

    story.append(
        Paragraph("AI STUDY ASSISTANT - STUDY NOTES", title_style)
    )

    for line in summary.split("\n"):

        line = line.strip()

        if not line:
            story.append(Spacer(1, 5))
            continue

        if line.startswith("#"):
            heading = line.lstrip("#").strip()

            story.append(
                Paragraph(escape(heading), heading_style)
            )

        elif line.startswith(("- ", "* ")):
            bullet_text = escape(line[2:])

            story.append(
                Paragraph(
                    "&#8226; " + bullet_text,
                    body_style
                )
            )

        else:
            story.append(
                Paragraph(escape(line), body_style)
            )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()
