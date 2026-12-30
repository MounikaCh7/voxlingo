
import uuid

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel, HttpUrl

from services.dubbing_pipeline import dub_video_from_url


router = APIRouter(
    prefix="/api",
    tags=["Video Dubbing"]
)


# Store the status of each dubbing job
jobs = {}


class DubbingRequest(BaseModel):
    video_url: HttpUrl
    target_language: str


# This function runs the dubbing pipeline in the background
def process_dubbing_job(
    job_id,
    video_url,
    target_language
):

    try:
        # Update the job's progress message
        def update_progress(message):
            jobs[job_id]["message"] = message

        jobs[job_id]["status"] = "processing"
        jobs[job_id]["message"] = "Starting dubbing process..."

        # Run the existing dubbing pipeline
        result = dub_video_from_url(
            video_url=video_url,
            target_language=target_language,
            progress_callback=update_progress
        )

        # Save the completed result
        jobs[job_id]["status"] = "completed"
        jobs[job_id]["message"] = "Dubbing completed successfully!"

        jobs[job_id]["result"] = {
            "source_language": result["source_language"],
            "target_language": result["target_language"],
            "original_video": result["original_video"],
            "dubbed_video": result["output_video"]
        }

    except Exception as error:

        jobs[job_id]["status"] = "failed"
        jobs[job_id]["message"] = str(error)


# Start a new dubbing request
@router.post("/dub")
def dub_video(
    request: DubbingRequest,
    background_tasks: BackgroundTasks
):

    if not request.target_language.strip():
        raise HTTPException(
            status_code=400,
            detail="Please select a target language!"
        )

    job_id = str(uuid.uuid4())

    jobs[job_id] = {
        "status": "queued",
        "message": "Your video is waiting to be processed."
    }

    background_tasks.add_task(
        process_dubbing_job,
        job_id,
        str(request.video_url),
        request.target_language
    )

    return {
        "job_id": job_id,
        "status": "queued",
        "message": "Dubbing job created successfully!"
    }


# Get the latest status of a dubbing job
@router.get("/status/{job_id}")
def get_job_status(job_id: str):

    job = jobs.get(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Dubbing job not found!"
        )

    return {
        "job_id": job_id,
        **job
    }
