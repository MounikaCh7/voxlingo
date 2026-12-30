
import whisper

# Load the Whisper model
model = whisper.load_model(
    "small",
    device="cpu"
)


def transcribe_audio(audio_path):

    result = model.transcribe(
        str(audio_path),
        word_timestamps=True,
        fp16=False
    )

    return {
        "language": result["language"],
        "segments": result["segments"]
    }
