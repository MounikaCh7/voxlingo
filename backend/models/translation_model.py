
import os
import json
import requests

from pathlib import Path
from dotenv import load_dotenv


# -----------------------------------------
# 1. Locate and load the environment file
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

env_path = BASE_DIR / ".env"

load_dotenv(dotenv_path=env_path)


# -----------------------------------------
# 2. Read the OpenRouter API key
# -----------------------------------------

API_KEY = os.getenv("OPENROUTER_API_KEY")

if not API_KEY:
    raise ValueError("OpenRouter API key not found!")


# -----------------------------------------
# 3. OpenRouter API configuration
# -----------------------------------------

API_URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL_NAME = "openai/gpt-6.2-sol"


# -----------------------------------------
# 4. Translation function
# -----------------------------------------

def translate_segments(segments, target_language):

    # Extract segment IDs and original text
    input_segments = []

    for index, segment in enumerate(segments, start=1):

        input_segments.append({
            "id": segment.get("id", index),
            "text": segment["text"]
        })


    # Prepare the translation prompt
    prompt = f"""
You are a professional multilingual video translator.

Translate the following conversation into {target_language}.

Important instructions:

1. Understand the complete conversation before translating.
2. Translate each segment separately.
3. Preserve the original meaning and context.
4. Translate idioms and expressions according to their intended meaning.
5. Use natural, conversational {target_language}.
6. Do not add or remove information.
7. Preserve the original segment IDs.
8. Return only valid JSON.
9. Do not include explanations or markdown code fences.

Required JSON structure:

{{
    "translations": [
        {{
            "id": 1,
            "text": "Translated sentence"
        }}
    ]
}}

English segments:

{json.dumps(input_segments, ensure_ascii=False)}
"""


    # Prepare request headers
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }


    # Prepare request body
    data = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }


    # Send one API request for all segments
    response = requests.post(
        API_URL,
        headers=headers,
        json=data,
        timeout=120
    )


    # Check API response
    response.raise_for_status()


    # Convert response into Python dictionary
    result = response.json()


    # Extract translated text
    translated_text = result["choices"][0]["message"]["content"]


    # Validate translated text
    if not isinstance(translated_text, str) or not translated_text.strip():
        raise ValueError("The model returned empty translation text!")


    # Convert JSON response into dictionary
    try:
        translation_result = json.loads(translated_text)

    except json.JSONDecodeError:
        raise ValueError(
            "The model did not return valid JSON. "
            "Please inspect the translation response."
        )


    # Extract translations
    translations = translation_result.get("translations")

    if not isinstance(translations, list):
        raise ValueError(
            "The response does not contain a translations list!"
        )


    # Check translation count
    if len(translations) != len(input_segments):
        raise ValueError("Translation segment count does not match!")


    # Create translation lookup dictionary
    translations_by_id = {}

    for item in translations:

        segment_id = item.get("id")
        translated_line = item.get("text")

        if segment_id in translations_by_id:
            raise ValueError(
                f"Duplicate translation ID: {segment_id}"
            )

        if not isinstance(translated_line, str) or not translated_line.strip():
            raise ValueError(
                f"Empty translation for segment: {segment_id}"
            )

        translations_by_id[segment_id] = translated_line.strip()


    # -----------------------------------------
    # 5. Match translations with original segments
    # -----------------------------------------

    translated_segments = []

    for index, segment in enumerate(segments, start=1):

        segment_id = segment.get("id", index)

        if segment_id not in translations_by_id:
            raise ValueError(
                f"Missing translation for segment: {segment_id}"
            )

        # Copy all original segment information
        translated_segment = segment.copy()

        # Add translation information
        translated_segment["id"] = segment_id

        translated_segment["original_text"] = segment["text"]

        translated_segment["translated_text"] = (
            translations_by_id[segment_id]
        )

        # Preserve original timestamps, duration,
        # speaker ID, voice type and TTS voice.
        translated_segments.append(translated_segment)


    # Return translated segments
    return translated_segments
