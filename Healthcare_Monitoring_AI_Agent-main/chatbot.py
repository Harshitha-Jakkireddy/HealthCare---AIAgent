import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")


def handle_query(user_id, text):
    try:
        response = model.generate_content(
            f"""
            You are a healthcare assistant.

            User ID: {user_id}

            User Question:
            {text}

            Give educational advice only.
            Never diagnose diseases.
            """
        )

        return response.text

    except Exception as e:
        return f"Gemini Error: {e}"