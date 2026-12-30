
from pathlib import Path

from services.video_downloader import (
    get_video_info,
    download_video
)

from services.audio_extractor import extract_audio

from models.asr_model import transcribe_audio

from services.speaker_service import detect_speakers

from services.speaker_mapping import map_speakers_to_segments

from models.translation_model import translate_segments

from services.tts_service import generate_segment_speech

from services.audio_compositor import compose_audio

from video_compositor import compose_video


BASE_DIR = Path(__file__).resolve().parent.parent

AUDIO_DIR = BASE_DIR / "audio"
OUTPUT_DIR = BASE_DIR / "outputs"

MAX_VIDEO_DURATION = 90


def dub_video_from_url(
    video_url,
    target_language,
    progress_callback=None
):

    # Send progress messages to the terminal and callback
    def report_progress(message):
        print(message)

        if progress_callback is not None:
            progress_callback(message)


    # 1. Get video information
    report_progress("Getting video information...")

    video_info = get_video_info(video_url)

    duration = video_info.get("duration")

    if duration is None:
        raise ValueError("Could not determine video duration!")

    duration = float(duration)

    # 2. Check the 90-second limit
    if duration <= 0 or duration > MAX_VIDEO_DURATION:
        raise ValueError(
            "Video duration must be between 1 and 90 seconds!"
        )

    # 3. Download the video
    report_progress("Downloading video...")

    video_path = download_video(video_url)

    if video_path is None:
        raise RuntimeError("Video download failed!")

    video_path = Path(video_path)

    # 4. Extract audio
    report_progress("Extracting audio...")

    audio_path = extract_audio(video_path)

    if audio_path is None:
        raise RuntimeError("Audio extraction failed!")

    # 5. Transcribe audio
    report_progress("Transcribing speech...")

    transcription = transcribe_audio(audio_path)

    whisper_segments = transcription["segments"]

    if not whisper_segments:
        raise ValueError("No speech detected in the video!")

    # 6. Detect speakers and classify voices
    report_progress("Detecting speakers and classifying voices...")

    speaker_result = detect_speakers(audio_path)

    # 7. Map speakers to transcription segments
    report_progress("Mapping speakers to speech segments...")

    mapped_segments = map_speakers_to_segments(
        whisper_segments,
        speaker_result["speaker_segments"],
        speaker_result["voice_mapping"]
    )

    # 8. Translate speech
    report_progress("Translating speech...")

    translated_segments = translate_segments(
        mapped_segments,
        target_language
    )

    # 9. Generate and synchronize speech
    report_progress("Generating and synchronizing dubbed speech...")

    generated_segments = generate_segment_speech(
        translated_segments
    )

    # 10. Compose complete dubbed audio
    report_progress("Composing final dubbed audio...")

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    video_id = video_info.get("id") or "output"

    final_audio_path = (
        AUDIO_DIR / f"{video_id}_final_dubbed_audio.wav"
    )

    compose_audio(
        generated_segments,
        final_audio_path,
        duration
    )

    # 11. Combine dubbed audio with original video
    report_progress("Creating final dubbed video...")

    output_video_path = (
        OUTPUT_DIR / f"{video_id}_dubbed_video.mp4"
    )

    final_video_path = compose_video(
        video_path,
        final_audio_path,
        output_video_path
    )

    report_progress("Voxlingo dubbing completed!")

    return {
        "video_info": video_info,
        "source_language": transcription["language"],
        "target_language": target_language,
        "total_duration": duration,
        "segments": generated_segments,
        "output_video": str(final_video_path),
        "original_video": video_path.name
    }
