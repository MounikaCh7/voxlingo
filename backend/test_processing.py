from services.video_downloader import download_video
from services.audio_extractor import extract_audio

video_url = input("Enter video URL: ")

# Step 1: Download video
video_path = download_video(video_url)

if video_path:
    print("Video downloaded:", video_path)

    # Step 2: Extract audio
    audio_path = extract_audio(video_path)

    if audio_path:
        print("Audio extracted:", audio_path)
else:
    print("Video download failed.")