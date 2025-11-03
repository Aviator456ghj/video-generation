let generatedVideoPath = "";

document.getElementById("generate-video-btn").addEventListener("click", () => {
    const prompt = document.getElementById("prompt-input").value;

    fetch("/api/generate-video", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ prompt }),
    })
    .then(response => response.json())
    .then(data => {
        generatedVideoPath = data.path;
        const videoElement = document.getElementById("generated-video");
        videoElement.src = generatedVideoPath;
        videoElement.style.display = "block";
    })
    .catch(error => {
        console.error("Error:", error);
    });
});

document.getElementById("generate-script-btn").addEventListener("click", () => {
    const idea = document.getElementById("idea-input").value;

    fetch("/api/generate-script", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ idea }),
    })
    .then(response => response.json())
    .then(data => {
        document.getElementById("script-output").textContent = data.script;
    })
    .catch(error => {
        console.error("Error:", error);
    });
});

document.getElementById("split-video-btn").addEventListener("click", () => {
    if (!generatedVideoPath) {
        alert("Please generate a video first.");
        return;
    }

    fetch("/api/split-video", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ video_path: generatedVideoPath }),
    })
    .then(response => response.json())
    .then(data => {
        const sceneList = document.getElementById("scene-list");
        sceneList.innerHTML = "";
        data.scenes.forEach(scene => {
            const listItem = document.createElement("li");
            listItem.textContent = `Scene: ${scene[0].get_timecode()} - ${scene[1].get_timecode()}`;
            sceneList.appendChild(listItem);
        });
    })
    .catch(error => {
        console.error("Error:", error);
    });
});