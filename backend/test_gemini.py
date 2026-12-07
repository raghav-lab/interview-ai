from app.core.config import settings
from google import genai

client = genai.Client(
    api_key=settings.gemini_api_key
)

response = client.models.generate_content(
    model=settings.gemini_model,
    contents="Generate one simple Python interview question."
)

print(response.text)