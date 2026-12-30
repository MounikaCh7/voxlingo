
import subprocess
from pathlib import Path


def compose_video(
    video_path,
    dubbed_audio_path,
    output_path
):
    video_path = Path(video_path)
    dubbed_audio_path = Path(dubbed_audio_path)
    output_path = Path(output_path)

    # Check input files
    if not video_path.exists():
        raise FileNotFoundError("Original video not found!")

    if not dubbed_audio_path.exists():
        raise FileNotFoundError("Dubbed audio not found!")

    # Create output directory
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-i", str(dubbed_audio_path),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        str(output_path)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Video composition failed:\n{result.stderr}"
        )

    print("Video composition successful!")
    print("Output video:", output_path)

    return output_path
