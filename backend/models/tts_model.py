
import os
import requests

from pathlib import Path
from dotenv import load_dotenv


# -----------------------------------------
# 1. Locate and load environment file
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

env_path = BASE_DIR / ".env"

load_dotenv(dotenv_path=env_path)


# -----------------------------------------
# 2. Read OpenRouter API key
# -----------------------------------------

API_KEY = os.getenv("OPENROUTER_API_KEY")

if not API_KEY:
    raise ValueError("OpenRouter API key not found!")


# -----------------------------------------
# 3. OpenRouter TTS configuration
# -----------------------------------------

API_URL = "https://openrouter.ai/api/v1/audio/speech"

MODEL_NAME = "google/gemini-3.8-flash-tts"


# -----------------------------------------
# 4. Voice mapping
# -----------------------------------------

VOICE_MAPPING = {
    "female": "Leda",
    "male": "Charon"
}

ALLOWED_VOICES = set(VOICE_MAPPING.values())


# -----------------------------------------
# 5. Speech generation function
# -----------------------------------------

def generate_speech(
    text,
    output_filename,
    speaker_gender="female",
    tts_voice=None
):

    # Validate input text
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Speech text cannot be empty!")

    # Select voice
    if tts_voice is not None:

        selected_voice = tts_voice

        if selected_voice not in ALLOWED_VOICES:
            raise ValueError("Unsupported TTS voice!")

    else:

        speaker_gender = speaker_gender.lower()

        if speaker_gender not in VOICE_MAPPING:
            raise ValueError(
                "speaker_gender must be 'female' or 'male'"
            )

        selected_voice = VOICE_MAPPING[speaker_gender]


    # Prepare request headers
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }


    # Prepare request body
    data = {
        "model": MODEL_NAME,
        "input": text,
        "voice": selected_voice,
        "response_format": "wav"
    }


    # Send TTS request
    response = requests.post(
        API_URL,
        headers=headers,
        json=data,
        timeout=120
    )

    response.raise_for_status()


    # Create audio directory
    audio_dir = BASE_DIR / "audio"

    audio_dir.mkdir(parents=True, exist_ok=True)


    # Create output WAV path
    audio_path = (
        audio_dir /
        Path(output_filename).with_suffix(".wav").name
    )


    # Save generated speech
    with open(audio_path, "wb") as audio_file:
        audio_file.write(response.content)


    return audio_path
