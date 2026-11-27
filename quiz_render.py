import streamlit as st


def render_question(question, question_index, run_id):
    """
    Display an interactive question based on its type.
    Returns the user's answer.
    """

    question_type = question["type"]
    question_text = question["question"]
    data = question.get("data", {})

    key = f"quiz_{run_id}_{question_index}"

    st.markdown(f"### {question_text}")

    # --------------------------------
    # 1. FILL IN THE BLANKS
    # --------------------------------

    if question_type == "fill_blank":

        sentence = data.get("sentence", question_text)

        st.info(sentence)

        answer = st.text_input(
            "Your answer",
            key=f"{key}_blank"
        )

        return answer.strip() if answer.strip() else None

    # --------------------------------
    # 2. TRUE OR FALSE
    # --------------------------------

    elif question_type == "true_false":

        answer = st.radio(
            "Choose your answer",
            [True, False],
            format_func=lambda x: "True" if x else "False",
            index=None,
            key=f"{key}_tf"
        )

        return answer

    # --------------------------------
    # 3. MATCH THE FOLLOWING
    # --------------------------------

    elif question_type == "match_following":

        left_items = data["left"]
        right_items = data["right"]

        st.write("Match each item with the correct option.")

        answers = {}

        for i, item in enumerate(left_items):

            selected = st.selectbox(
                item,
                options=[None] + right_items,
                format_func=lambda x: "Select an option" if x is None else x,
                key=f"{key}_match_{i}"
            )

            answers[item] = selected

        if all(value is not None for value in answers.values()):
            return answers

        return None

    # --------------------------------
    # 4. ARRANGE IN ORDER
    # --------------------------------

    elif question_type == "ordering":

        items = data["items"]

        st.write("Select the correct sequence.")

        answers = []

        for i in range(len(items)):

            selected = st.selectbox(
                f"Position {i + 1}",
                options=[None] + items,
                format_func=lambda x: "Select an item" if x is None else x,
                key=f"{key}_order_{i}"
            )

            answers.append(selected)

        if (
            all(item is not None for item in answers)
            and len(set(answers)) == len(items)
        ):
            return answers

        return None

    # --------------------------------
    # 5. ASSERTION AND REASON
    # --------------------------------

    elif question_type == "assertion_reason":

        st.info(f"**Assertion:** {data['assertion']}")

        st.info(f"**Reason:** {data['reason']}")

        options = data["options"]

        answer = st.radio(
            "Select the correct option",
            options=list(range(len(options))),
            format_func=lambda i: (
                f"{chr(65 + i)}. {options[i]}"
            ),
            index=None,
            key=f"{key}_assertion"
        )

        return answer

    # --------------------------------
    # 6. MULTIPLE CORRECT ANSWERS
    # --------------------------------

    elif question_type == "multiple_select":

        options = data["options"]

        answer = st.multiselect(
            "Select all correct answers",
            options=list(range(len(options))),
            format_func=lambda i: options[i],
            key=f"{key}_multiple"
        )

        return answer if answer else None

    # --------------------------------
    # 7. NUMERICAL ANSWER
    # --------------------------------

    elif question_type == "numerical":

        unit = data.get("unit", "")

        answer = st.text_input(
            f"Enter your numerical answer ({unit})",
            key=f"{key}_numerical"
        )

        if not answer.strip():
            return None

        try:
            return float(answer)

        except ValueError:
            st.warning("Please enter a valid number.")
            return None

    # --------------------------------
    # 8. SCENARIO-BASED QUESTIONS
    # --------------------------------

    elif question_type == "scenario":

        options = data["options"]

        answer = st.radio(
            "Choose the best solution",
            options=list(range(len(options))),
            format_func=lambda i: (
                f"{chr(65 + i)}. {options[i]}"
            ),
            index=None,
            key=f"{key}_scenario"
        )

        return answer

    # --------------------------------
    # 9. SHORT ANSWER
    # --------------------------------

    elif question_type == "short_answer":

        answer = st.text_area(
            "Write your answer",
            key=f"{key}_short"
        )

        return answer.strip() if answer.strip() else None

    else:

        st.error("Unsupported question type.")

        return None