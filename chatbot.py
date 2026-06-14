import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Use the new google-genai SDK
try:
    from google import genai
    from google.genai import types

    _client = None

    def _get_client():
        global _client
        if _client is None:
            if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
                raise ValueError("GEMINI_API_KEY is not set. Please add it to your .env file.")
            _client = genai.Client(api_key=GEMINI_API_KEY)
        return _client

    def handle_query(user_id, text):
        try:
            client = _get_client()
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"""You are a healthcare assistant.

User ID: {user_id}

User Question:
{text}

Give educational advice only. Never diagnose diseases."""
            )
            return response.text
        except ValueError as e:
            return f"⚠️ Configuration error: {e}"
        except Exception as e:
            return f"❌ Gemini Error: {e}"

except ImportError:
    # Fallback to old SDK if new one not available
    try:
        import google.generativeai as genai_old

        if GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here":
            genai_old.configure(api_key=GEMINI_API_KEY)
            _model = genai_old.GenerativeModel("gemini-2.5-flash")
        else:
            _model = None

        def handle_query(user_id, text):
            if not _model:
                return "⚠️ GEMINI_API_KEY is not set. Please add it to your .env file."
            try:
                response = _model.generate_content(
                    f"""You are a healthcare assistant.

User ID: {user_id}

User Question:
{text}

Give educational advice only. Never diagnose diseases."""
                )
                return response.text
            except Exception as e:
                return f"❌ Gemini Error: {e}"

    except ImportError:
        def handle_query(user_id, text):
            return "❌ Gemini SDK not installed. Run: pip install google-genai"
