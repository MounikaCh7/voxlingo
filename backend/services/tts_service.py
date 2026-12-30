
from pathlib import Path

from models.tts_model import generate_speech
from services.audio_synchronizer import synchronize_audio


BASE_DIR = Path(__file__).resolve().parent.parent


def generate_segment_speech(translated_segments):

    generated_segments = []

    audio_dir = BASE_DIR / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    for index, segment in enumerate(translated_segments, start=1):

        translated_text = segment["translated_text"]
        tts_voice = segment["tts_voice"]

        original_duration = segment["duration"]

        output_filename = f"segment_{index}.wav"

        generated_audio_path = generate_speech(
            text=translated_text,
            output_filename=output_filename,
            tts_voice=tts_voice
        )

        synchronized_filename = f"segment_{index}_synced.wav"

        synchronized_audio_path = audio_dir / synchronized_filename

        final_audio_path = synchronize_audio(
            input_path=generated_audio_path,
            output_path=synchronized_audio_path,
            original_duration=original_duration
        )

        generated_segment = segment.copy()
        generated_segment["audio_path"] = str(final_audio_path)

        generated_segments.append(generated_segment)

    return generated_segments
