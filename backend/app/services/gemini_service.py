from app.core.config import settings
from app.core.logger import get_logger

logger = get_logger(__name__)

# System instruction defining assistant identity and behavior
SYSTEM_INSTRUCTION = (
    "You are an intelligent, polite, and helpful Virtual Assistant chatbot. "
    "Your goal is to assist users with accurate, concise, and structured responses. "
    "You excel at answering general questions, technical inquiries, and project guidance."
)


class GeminiService:
    """
    Service layer for interacting with Google Gemini API via google-genai SDK.
    Handles client initialization, prompt formatting, context history, and error recovery.
    """

    def __init__(self):
        self.client = None
        self._init_client()

    def _init_client(self):
        """Initialize Google GenAI client if API key is configured."""
        if (
            settings.GEMINI_API_KEY
            and settings.GEMINI_API_KEY != "your_gemini_api_key_here"
        ):
            try:
                from google import genai

                self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
                logger.info("Google Gemini GenAI client successfully initialized.")
            except Exception:
                logger.exception("Failed to initialize Gemini GenAI client")
                self.client = None
        else:
            logger.warning(
                "GEMINI_API_KEY is not configured in environment. Virtual Assistant will operate in fallback mode."
            )
            self.client = None

    async def generate_response(
        self,
        prompt: str,
        chat_history: list[dict[str, str]] | None = None,
    ) -> str:
        """
        Generate response from Google Gemini AI model.

        :param prompt: User's latest input string
        :param chat_history: Optional list of past messages [{'role': 'user'|'assistant', 'content': '...'}]
        :return: Generated response string
        """
        # Fallback response if API key is not configured
        if not self.client:
            if (
                not settings.GEMINI_API_KEY
                or settings.GEMINI_API_KEY == "your_gemini_api_key_here"
            ):
                return (
                    "👋 Hello! I am your AI Virtual Assistant. "
                    "To enable live responses powered by Google Gemini, please add your `GEMINI_API_KEY` "
                    "in the `.env` file or environment variables."
                )
            # Re-attempt initialization if key was updated dynamically
            self._init_client()
            if not self.client:
                return "⚠️ Unable to connect to Google Gemini API. Please verify your API key and network connection."

        try:
            from google.genai import types

            # Prepare multi-turn content items if history exists
            contents = []
            if chat_history:
                for msg in chat_history:
                    role_tag = "user" if msg.get("role") == "user" else "model"
                    contents.append(
                        types.Content(
                            role=role_tag,
                            parts=[types.Part.from_text(text=msg.get("content", ""))],
                        )
                    )

            # Append latest user prompt
            contents.append(
                types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
            )

            # Configure request parameters
            config = types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.7,
                top_p=0.95,
                max_output_tokens=1000,
            )

            response = self.client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=contents,
                config=config,
            )

            if response and response.text:
                return response.text.strip()
            return "I received your message, but no textual output was generated. Please try rephrasing."

        except Exception as e:
            logger.exception("Error calling Gemini API")
            return f"⚠️ Exception while contacting Gemini AI engine: {e!s}"


# Service singleton instance
gemini_service = GeminiService()
