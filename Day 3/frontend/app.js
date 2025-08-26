const form = document.getElementById('ttsForm');
const textInput = document.getElementById('textInput');
const statusDiv = document.getElementById('status');
const audioSection = document.getElementById('audioSection');
const audioPlayer = document.getElementById('audioPlayer');

form.addEventListener('submit', async (event) => {
    event.preventDefault();

    const text = textInput.value.trim();
    if (!text) {
        statusDiv.textContent = "Text likhiye pehle!";
        return;
    }
    statusDiv.textContent = "Audio bana rahe hain, ruk jaiye...";
    audioSection.style.display = "none";
    audioPlayer.src = "";

    try {
        const response = await fetch("http://localhost:8000/api/generate-audio", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text })
        });

        if (!response.ok) {
            const err = await response.json();
            statusDiv.textContent = `Error: ${err.detail || err.errorMessage || "Kuch galat ho gaya!"}`;
            return;
        }

        const data = await response.json();

        if (data.audioUrl) {
            audioPlayer.src = data.audioUrl;
            audioSection.style.display = "block";
            statusDiv.textContent = "Bun gaya audio! Sun lo:";
        } else {
            statusDiv.textContent = "Audio URL nahi mila!";
        }

    } catch (error) {
        statusDiv.textContent = `Network error: ${error.message}`;
    }
});
