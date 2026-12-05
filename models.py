<<<<<<< HEAD
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    import streamlit as st
except ImportError:
    st = None

import google.generativeai as genai


DEFAULT_MODEL_NAME = "gemini-2.5-flash"


def get_api_key(key_name: str = "GEMINI_API_KEY") -> str:
    """Loads the API key from Streamlit secrets first, then environment variables."""
    if st is not None:
        try:
            if key_name in st.secrets and str(st.secrets[key_name]).strip():
                return str(st.secrets[key_name]).strip()
        except Exception:
            pass

    value = os.getenv(key_name, "").strip()
    if not value:
        raise ValueError(f"Missing {key_name}. Add it to .env locally or Streamlit Secrets on cloud.")
    return value


def list_available_models() -> list[str]:
    """Lists available model names using the configured API key."""
    genai.configure(api_key=get_api_key())
    return [m.name for m in genai.list_models()]


def generate_chat_reply(
    user_message: str,
    system_instruction: str,
    chat_history: list[dict] | None = None,
    model_name: str = DEFAULT_MODEL_NAME,
) -> str:
    """
    Sends conversation turns and the auto-updated system_instruction to Gemini.
    No extra tools or system permissions are attached.
    """
    genai.configure(api_key=get_api_key())

    model = genai.GenerativeModel(
        model_name=model_name,
        system_instruction=system_instruction,
    )

    formatted_turns = []
    for turn in (chat_history or [])[-8:]:
        role = "User" if turn.get("role") == "user" else "Assistant"
        content = (turn.get("content") or "").strip()
        if content:
            formatted_turns.append(f"{role}: {content}")
    formatted_turns.append(f"User: {user_message.strip()}")
    prompt_text = "\n\n".join(formatted_turns)

    response = model.generate_content(prompt_text)
    return (getattr(response, "text", None) or "No response text returned.").strip()
=======
# check_models.py

import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

for model in genai.list_models():
    print(model.name)
>>>>>>> da3edb27e691910243e66702ca012f2c9292eeff
