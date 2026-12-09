
import yt_dlp

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DOWNLOADS_DIR = BASE_DIR / "downloads"


def get_video_info(video_url):

    ydl_options = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "noplaylist": True,
        "js_runtimes": {
            "node": {}
        }
    }

    with yt_dlp.YoutubeDL(ydl_options) as ydl:

        info = ydl.extract_info(
            video_url,
            download=False
        )

        return {
            "id": info.get("id"),
            "title": info.get("title"),
            "duration": info.get("duration"),
            "webpage_url": info.get("webpage_url")
        }


def download_video(video_url):

    DOWNLOADS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    downloaded_path = None

    def progress_hook(info):

        nonlocal downloaded_path

        if info.get("status") == "finished":
            downloaded_path = info.get("filename")

    ydl_options = {
        "format": "best",
        "outtmpl": str(
            DOWNLOADS_DIR / "%(title).100s [%(id)s].%(ext)s"
        ),
        "noplaylist": True,
        "js_runtimes": {
            "node": {}
        },
        "progress_hooks": [progress_hook]
    }

    with yt_dlp.YoutubeDL(ydl_options) as ydl:

        ydl.download([video_url])

    if downloaded_path:

        video_path = Path(downloaded_path)

        if video_path.exists():
            return video_path

    return None
