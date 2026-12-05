import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

DEFAULT_MODEL = "gemini-2.5-flash"


def get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "Missing API key. Set GEMINI_API_KEY in your .env file or environment."
        )
    return genai.Client(api_key=api_key.strip())


def list_available_models() -> list[str]:
    client = get_client()
    names: list[str] = []
    for model in client.models.list():
        name = getattr(model, "name", None)
        if name:
            names.append(name)
    return names


def generate_response(prompt: str, model: str = DEFAULT_MODEL) -> str:
    client = get_client()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
    )
    return response.text or ""


def generate_chat_reply(
    user_message: str,
    system_instruction: str,
    chat_history: list[dict] | None = None,
    model: str = DEFAULT_MODEL,
) -> str:
    client = get_client()
    contents: list[types.Content] = []

    for msg in chat_history or []:
        role = "model" if msg.get("role") == "assistant" else "user"
        text = msg.get("content") or ""
        if text:
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=text)],
                )
            )

    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_message)],
        )
    )

    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
        ),
    )
    return response.text or ""


if __name__ == "__main__":
    for name in list_available_models():
        print(name)