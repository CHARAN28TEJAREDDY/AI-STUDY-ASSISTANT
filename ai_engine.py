import streamlit as st
import time
from google import genai

# Initialize Gemini
client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

def _format_chat_history(chat_history):
    formatted_history = []

    for message in chat_history:
        role = "model" if message["role"] == "assistant" else "user"

        formatted_history.append({
            "role": role,
            "parts": [
                {"text": message["content"]}
            ]
        })

    return formatted_history


class GeminiResponseStream:
    """Yield Gemini text chunks and expose any error after streaming finishes."""

    def __init__(self, formatted_history):
        self.formatted_history = formatted_history
        self.error = None

    def __iter__(self):
        model_name = "gemini-3.5-flash-lite"
        retry_delays = (2, 4, 8)
        response_started = False

        for attempt in range(len(retry_delays) + 1):
            try:
                for chunk in client.models.generate_content_stream(
                    model=model_name,
                    contents=self.formatted_history,
                ):
                    text = chunk.text
                    if text:
                        response_started = True
                        yield text

                if not response_started:
                    self.error = "Gemini returned an empty response. Please try again."
                return

            except Exception as error:
                error_message = str(error)
                is_unavailable = (
                    "503" in error_message or "UNAVAILABLE" in error_message
                )

                # Retry capacity errors only before text is shown, to avoid
                # repeating already-streamed text in the chat.
                if is_unavailable and not response_started and attempt < len(retry_delays):
                    time.sleep(retry_delays[attempt])
                    continue

                if is_unavailable:
                    self.error = (
                        "Gemini is temporarily busy. Please send your message again "
                        "in a little while."
                    )
                else:
                    self.error = f"AI Error: {error_message}"
                return


def get_ai_response_stream(chat_history):
    return GeminiResponseStream(_format_chat_history(chat_history))


def get_ai_response(chat_history):
    """Non-streaming compatibility helper for callers that need a full string."""
    response_stream = get_ai_response_stream(chat_history)
    response = "".join(response_stream)

    if response_stream.error:
        return f"AI Error: {response_stream.error}"

    return response
