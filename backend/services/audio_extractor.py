
import subprocess

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

AUDIO_DIR = BASE_DIR / "audio"

FFMPEG_PATH = (
    r"C:\Users\chebr\Downloads\ffmpeg-9.1-essentials_build"
    r"\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"
)


def extract_audio(video_path):

    video_path = Path(video_path)

    AUDIO_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    audio_path = AUDIO_DIR / f"{video_path.stem}.wav"

    command = [
        FFMPEG_PATH,
        "-y",
        "-i", str(video_path),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        str(audio_path)
    ]

    try:

        subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

        if audio_path.exists():
            return audio_path

        return None

    except subprocess.CalledProcessError as error:

        print("Audio extraction failed:")
        print(error.stderr)

        return None

    except FileNotFoundError:

        print("FFmpeg executable not found.")

        return None
