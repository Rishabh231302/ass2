import json
import logging
import google.generativeai as genai
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type
from config import GEMINI_API_KEY, MODEL_NAME

logger = logging.getLogger(__name__)

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)

# Define the expected JSON structure for the LLM
SYSTEM_PROMPT = """
You are a data extraction assistant. Analyze the provided text and extract the following information.
You MUST respond ONLY with a valid JSON object. Do not include markdown blocks like ```json.
The JSON must strictly follow this structure:
{
  "summary": "A 2 to 3 sentence summary of the text.",
  "entities": {
    "people": ["List of people names"],
    "places": ["List of places"],
    "organizations": ["List of organizations"]
  },
  "sentiment": "positive, neutral, or negative",
  "sentiment_confidence": 0.0 to 1.0,
  "questions": ["Question 1", "Question 2", "Question 3"]
}
"""

@retry(
    wait=wait_exponential(multiplier=1, min=4, max=20),
    stop=stop_after_attempt(4),
    retry=retry_if_exception_type(Exception),
    before_sleep=lambda retry_state: logger.warning(f"API call failed, retrying... Attempt {retry_state.attempt_number}")
)
def analyze_chunk_with_llm(chunk: str) -> dict:
    """Sends a chunk to the LLM and returns parsed JSON. Includes retry logic."""
    model = genai.GenerativeModel(
        model_name=MODEL_NAME,
        system_instruction=SYSTEM_PROMPT,
        generation_config={"response_mime_type": "application/json"}
    )
    
    response = model.generate_content(chunk)
    
    try:
        # Parse the response text as JSON
        result = json.loads(response.text)
        return result
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse LLM output as JSON: {e}. Output was: {response.text}")
        # Return a safe fallback structure if parsing completely fails
        return {
            "summary": "Error: Could not parse LLM output.",
            "entities": {"people": [], "places": [], "organizations": []},
            "sentiment": "neutral",
            "sentiment_confidence": 0.0,
            "questions": []
        }