
const API_URL = "http://127.0.0.1:8000";

const videoUrlInput = document.getElementById("videoUrl");
const targetLanguageInput = document.getElementById("targetLanguage");

const dubButton = document.getElementById("dubButton");
const statusMessage = document.getElementById("statusMessage");

const originalVideo = document.getElementById("originalVideo");
const dubbedVideo = document.getElementById("dubbedVideo");

const downloadButton = document.getElementById("downloadButton");


dubButton.addEventListener("click", async function () {

    const videoUrl = videoUrlInput.value.trim();
    const targetLanguage = targetLanguageInput.value;

    // Validate user inputs
    if (!videoUrl || !targetLanguage) {
        statusMessage.textContent =
            "Please enter a video URL and select a language.";

        return;
    }

    // Disable button while processing
    dubButton.disabled = true;
    statusMessage.textContent = "Starting your dubbing request...";

    // Hide previous video results
    originalVideo.removeAttribute("src");
    dubbedVideo.removeAttribute("src");
    downloadButton.hidden = true;

    try {

        // 1. Send dubbing request to backend
        const response = await fetch(`${API_URL}/api/dub`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                video_url: videoUrl,
                target_language: targetLanguage
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Could not start dubbing.");
        }

        const jobId = data.job_id;

        statusMessage.textContent = data.message;

        // 2. Check the job status
        await checkJobStatus(jobId);

    } catch (error) {

        statusMessage.textContent = error.message;

    } finally {

        dubButton.disabled = false;

    }

});


// Check the latest status of a dubbing job
async function checkJobStatus(jobId) {

    while (true) {

        const response = await fetch(
            `${API_URL}/api/status/${jobId}`
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Could not retrieve job status.");
        }

        // Display the current processing message
        statusMessage.textContent = data.message;

        // Stop if processing failed
        if (data.status === "failed") {
            throw new Error(data.message);
        }

        // Stop if processing completed
        if (data.status === "completed") {

            displayVideos(data.result);

            statusMessage.textContent =
                "Your video has been dubbed successfully!";

            return;
        }

        // Wait two seconds before checking again
        await new Promise(resolve => setTimeout(resolve, 2000));

    }

}


// Display original and dubbed videos
function displayVideos(result) {

    const originalFileName = result.original_video;

    const dubbedFileName =
        result.dubbed_video.split(/[\\/]/).pop();

    const originalUrl =
        `${API_URL}/videos/original/${encodeURIComponent(originalFileName)}`;

    const dubbedUrl =
        `${API_URL}/videos/dubbed/${encodeURIComponent(dubbedFileName)}`;

    originalVideo.src = originalUrl;
    dubbedVideo.src = dubbedUrl;

    downloadButton.href = dubbedUrl;
    downloadButton.hidden = false;

}
