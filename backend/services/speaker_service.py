import os
import requests

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get Colab API details
SPEAKER_API_URL = os.getenv("SPEAKER_API_URL")
SPEAKER_API_KEY = os.getenv("SPEAKER_API_KEY")


def detect_speakers(audio_path):

    url = f"{SPEAKER_API_URL}/process-speakers"

    headers = {
        "X-API-Key": SPEAKER_API_KEY
    }

    with open(audio_path, "rb") as audio_file:

        files = {
            "file": audio_file
        }

        response = requests.post(
            url,
            headers=headers,
            files=files,
            timeout=300
        )

    response.raise_for_status()

    return response.json()