
from pathlib import Path
from math import gcd

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly


SAMPLE_RATE = 24000


def convert_audio(audio, original_rate):

    # Convert stereo audio into mono if necessary
    if audio.ndim == 2:
        audio = audio.astype(np.float64).mean(axis=1)

    # Convert audio into floating-point format
    if np.issubdtype(audio.dtype, np.integer):
        limits = np.iinfo(audio.dtype)
        scale = max(abs(limits.min), limits.max)
        audio = audio.astype(np.float64) / scale

    else:
        audio = audio.astype(np.float64)

    # Convert sample rate to 24000 Hz
    if original_rate != SAMPLE_RATE:

        common = gcd(original_rate, SAMPLE_RATE)

        audio = resample_poly(
            audio,
            SAMPLE_RATE // common,
            original_rate // common
        )

    return audio


def compose_audio(segments, output_path, total_duration):

    if not segments:
        raise ValueError("No audio segments available!")

    if total_duration <= 0:
        raise ValueError("Total duration must be positive.")

    # Calculate the total number of samples
    total_samples = round(total_duration * SAMPLE_RATE)

    # Create an empty audio timeline
    final_audio = np.zeros(total_samples, dtype=np.float64)

    # Count how many speakers are active at each sample
    overlap_count = np.zeros(total_samples, dtype=np.int32)

    for index, segment in enumerate(segments, start=1):

        audio_path = Path(segment["audio_path"])

        start_time = segment["start"]

        if start_time < 0:
            raise ValueError(
                f"Segment {index} has an invalid start time."
            )

        # Convert starting timestamp into sample position
        start_sample = round(start_time * SAMPLE_RATE)

        # Read synchronized audio
        file_sample_rate, audio = wavfile.read(audio_path)

        # Convert audio to mono and the required sample rate
        audio = convert_audio(audio, file_sample_rate)

        end_sample = start_sample + len(audio)

        if end_sample > total_samples:
            raise ValueError(
                f"Segment {index} exceeds total audio duration."
            )

        # Add audio to the timeline
        final_audio[start_sample:end_sample] += audio

        # Track how many audio segments overlap
        overlap_count[start_sample:end_sample] += 1

        print(
            f"Segment {index} placed at "
            f"{start_time:.2f} seconds"
        )

    # Average overlapping audio to reduce clipping
    active_samples = overlap_count > 0

    final_audio[active_samples] /= overlap_count[active_samples]

    # Keep audio within the valid range
    final_audio = np.clip(final_audio, -1.0, 1.0)

    # Convert to 16-bit WAV format
    final_audio = np.round(final_audio * 32767).astype(np.int16)

    # Create output directory
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Save the complete audio
    wavfile.write(
        str(output_path),
        SAMPLE_RATE,
        final_audio
    )

    print("\nAll segments combined successfully!")
    print("Final audio:", output_path)
    print("Total duration:", len(final_audio) / SAMPLE_RATE)

    return output_path
