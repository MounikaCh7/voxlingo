
from services.video_downloader import get_video_info, download_video
from services.audio_extractor import extract_audio


MAX_DURATION = 90

video_url = input("Enter video URL: ")


# Step 1: Get video information
video_info = get_video_info(video_url)


if video_info:

    # Step 2: Get video duration
    duration = video_info.get("duration")

    if duration is None:
        print("Unable to determine video duration.")

    elif duration > MAX_DURATION:
        print("Video is too long!")
        print("Maximum allowed duration is 90 seconds.")

    else:
        print("Video duration is valid.")

        # Step 3: Download video
        video_path = download_video(video_url)

        if video_path:
            print("Video downloaded:", video_path)

            # Step 4: Extract audio
            audio_path = extract_audio(video_path)

            if audio_path:
                print("Audio extracted:", audio_path)

            else:
                print("Audio extraction failed.")

        else:
            print("Video download failed.")

else:
    print("Unable to retrieve video information.")
