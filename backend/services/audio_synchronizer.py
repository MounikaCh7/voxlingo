
import subprocess
import json
from pathlib import Path
from fractions import Fraction

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample


def get_audio_info(audio_path):

    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-select_streams", "a:0",
            "-show_entries", "stream=sample_rate,duration_ts,time_base",
            "-of", "json",
            str(audio_path)
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    stream = json.loads(result.stdout)["streams"][0]

    sample_rate = int(stream["sample_rate"])
    duration_ts = int(stream["duration_ts"])
    time_base = Fraction(stream["time_base"])

    sample_count = round(
        duration_ts * time_base * sample_rate
    )

    return sample_rate, sample_count


def get_audio_duration(audio_path):

    sample_rate, sample_count = get_audio_info(audio_path)

    return sample_count / sample_rate


def build_atempo_filter(speed_factor):

    filters = []

    while speed_factor > 2.0:
        filters.append("atempo=2.0")
        speed_factor /= 2.0

    filters.append(f"atempo={speed_factor:.12f}")

    return ",".join(filters)


def run_ffmpeg(input_path, output_path, audio_filter, sample_rate):

    result = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i", str(input_path),
            "-af", audio_filter,
            "-ar", str(sample_rate),
            "-acodec", "pcm_s16le",
            "-vn",
            str(output_path)
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"FFmpeg processing failed:\n{result.stderr}"
        )


def synchronize_audio(input_path, output_path, original_duration):

    sample_rate, generated_samples = get_audio_info(input_path)

    target_samples = round(original_duration * sample_rate)

    if target_samples <= 0:
        raise ValueError("Target duration must be positive.")

    # CASE 1: Generated audio is shorter.
    # Keep all speech and add silence at the end.
    if generated_samples < target_samples:

        rate, audio = wavfile.read(str(input_path))

        if rate != sample_rate:
            raise RuntimeError("Unexpected sample rate.")

        silence_samples = target_samples - len(audio)

        silence_shape = (silence_samples,) + audio.shape[1:]

        silence = np.zeros(silence_shape, dtype=audio.dtype)

        final_audio = np.concatenate((audio, silence), axis=0)

        wavfile.write(str(output_path), sample_rate, final_audio)

    # CASE 2: Generated audio is longer.
    # Speed up the complete speech first.
    # Then resample the complete result to the exact sample count.
    elif generated_samples > target_samples:

        speed_factor = generated_samples / target_samples

        temp_path = Path(output_path).with_name(
            Path(output_path).stem + "_temp.wav"
        )

        audio_filter = (
            f"{build_atempo_filter(speed_factor)},"
            "asetpts=PTS-STARTPTS"
        )

        run_ffmpeg(
            input_path,
            temp_path,
            audio_filter,
            sample_rate
        )

        rate, audio = wavfile.read(str(temp_path))

        if rate != sample_rate:
            raise RuntimeError("Unexpected sample rate.")

        # Resample the entire audio, including its ending.
        # This changes the complete waveform slightly rather
        # than cutting off the end.
        final_audio = resample(
            audio.astype(np.float64),
            target_samples,
            axis=0
        )

        if np.issubdtype(audio.dtype, np.integer):
            limits = np.iinfo(audio.dtype)
            final_audio = np.clip(
                np.rint(final_audio),
                limits.min,
                limits.max
            ).astype(audio.dtype)
        else:
            final_audio = final_audio.astype(audio.dtype)

        wavfile.write(
            str(output_path),
            sample_rate,
            final_audio
        )

        temp_path.unlink(missing_ok=True)

    # CASE 3: Already exactly the right number of samples.
    else:
        return input_path

    # FINAL VERIFICATION
    final_rate, final_samples = get_audio_info(output_path)

    if final_rate != sample_rate or final_samples != target_samples:
        raise RuntimeError(
            f"Duration verification failed. "
            f"Expected {target_samples} samples at {sample_rate} Hz, "
            f"but got {final_samples} samples at {final_rate} Hz."
        )

    return output_path
