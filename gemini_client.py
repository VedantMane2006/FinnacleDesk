"""The Gemini call (Module 1). The tracing and the error type are given; call_gemini() is yours to fill.

handler.py calls call_gemini(message_text, system_instruction) for every message, and shows the
reply and the token counts under the answer in the chat page.
"""

import logging
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langsmith import traceable
from tenacity import retry, stop_after_attempt, wait_exponential, RetryError

load_dotenv()  # the keys come from .env; never print them

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

MODEL_NAME = "gemini-3.5-flash-lite"


class GeminiAPIError(Exception):
    """Raised when Gemini still fails after the retries. handler.py turns it into a friendly reply."""


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def _make_gemini_call(message_text: str, system_instruction: str):
    """Helper function that makes the actual Gemini API call with retry logic.
    
    This function is decorated with @retry, so tenacity will automatically retry it
    up to 3 times with exponential backoff (1s, 2s, 4s) if it raises an exception.
    """
    logger.info("Calling Gemini API (attempt in progress)...")
    
    # Create the Gemini client with API key from environment
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    
    # Call the API with the specified model, message, and system instruction
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=message_text,
        config=types.GenerateContentConfig(system_instruction=system_instruction)
    )
    
    return response


# Given: LangSmith records each call as an AI step, with its model, tokens and cost.
# It reads the token counts from the "usage_metadata" in the dict you return.
@traceable(run_type="llm", name="gemini_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """Ask Gemini one question and return its answer with the real token counts.

    Use genai.Client(api_key=os.getenv("GEMINI_API_KEY")) and client.models.generate_content(), with
    model=MODEL_NAME, contents=message_text and
    config=types.GenerateContentConfig(system_instruction=system_instruction).

    If a call fails, try again: at most 3 attempts in all, waiting a little longer each time
    (for example with tenacity: stop_after_attempt(3), wait_exponential(multiplier=1, min=1, max=4)).
    If all 3 attempts fail, raise GeminiAPIError with a short message.

    Return a dict with:
    - reply: the answer's text ("" if there is none);
    - usage_metadata: {"input_tokens", "output_tokens", "total_tokens"}, read from the response's
      usage_metadata (prompt_token_count, candidates_token_count, total_token_count);
    - duration: the seconds the call took, including any retries.
    """
    # Record start time to track total duration including retries
    start_time = time.time()
    
    try:
        # Call the helper function which has retry logic
        response = _make_gemini_call(message_text, system_instruction)
        
        # Validate that usage_metadata has all required token count fields
        usage = response.usage_metadata
        if not hasattr(usage, 'prompt_token_count') or \
           not hasattr(usage, 'candidates_token_count') or \
           not hasattr(usage, 'total_token_count'):
            raise GeminiAPIError("Response missing required token count fields")
        
        # Extract the three token counts
        input_tokens = usage.prompt_token_count
        output_tokens = usage.candidates_token_count
        total_tokens = usage.total_token_count
        
        # Extract reply text, default to empty string if not present
        reply = response.text if hasattr(response, 'text') else ""
        
        # Calculate total duration including all retry attempts
        duration = time.time() - start_time
        
        # Return the structured result
        return {
            "reply": reply,
            "usage_metadata": {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens
            },
            "duration": duration
        }
        
    except RetryError as e:
        # All 3 retry attempts failed
        duration = time.time() - start_time
        logger.error(f"Gemini API failed after 3 attempts, took {duration:.2f}s")
        raise GeminiAPIError("Gemini unavailable after 3 attempts")
        
    except Exception as e:
        # Unexpected error (not a retry exhaustion)
        duration = time.time() - start_time
        logger.error(f"Unexpected error calling Gemini: {e}")
        raise GeminiAPIError(f"Failed to call Gemini: {e}")
