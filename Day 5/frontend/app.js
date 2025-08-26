// TTS Form and Playback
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

// Echo Bot logic
const startRecBtn = document.getElementById('startRecBtn');
const stopRecBtn = document.getElementById('stopRecBtn');
const uploadRecBtn = document.getElementById('uploadRecBtn');
const recordedAudioContainer = document.getElementById('recordedAudioContainer');
const recordedAudio = document.getElementById('recordedAudio');
const uploadStatus = document.getElementById('uploadStatus');

let mediaRecorder;
let audioChunks = [];
let recordedBlob;

startRecBtn.addEventListener('click', async () => {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        alert('Your browser does not support audio recording.');
        return;
    }
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);

        mediaRecorder.start();
        audioChunks = [];

        mediaRecorder.addEventListener('dataavailable', event => {
            audioChunks.push(event.data);
        });

        mediaRecorder.addEventListener('stop', () => {
            recordedBlob = new Blob(audioChunks, { type: 'audio/webm' });
            const audioUrl = URL.createObjectURL(recordedBlob);
            recordedAudio.src = audioUrl;
            recordedAudioContainer.style.display = 'block';
            uploadRecBtn.disabled = false;
        });

        startRecBtn.disabled = true;
        stopRecBtn.disabled = false;
        uploadRecBtn.disabled = true;
        uploadStatus.textContent = '';
    } catch (err) {
        alert('Could not start recording: ' + err.message);
    }
});

stopRecBtn.addEventListener('click', () => {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
        startRecBtn.disabled = false;
        stopRecBtn.disabled = true;
    }
});

uploadRecBtn.addEventListener('click', async () => {
    if (!recordedBlob) {
        uploadStatus.textContent = "No audio recorded!";
        return;
    }
    uploadStatus.textContent = "Uploading...";
    const formData = new FormData();
    // Give audio file a name with time stamp for uniqueness
    const filename = `echo_recording_${Date.now()}.webm`;
    formData.append('file', recordedBlob, filename);

    try {
        const response = await fetch('http://localhost:8000/upload-audio/', {
            method: 'POST',
            body: formData
        });
        if (response.ok) {
            const data = await response.json();
            uploadStatus.textContent = `Upload successful! 📦 Name: ${data.filename}, Type: ${data.content_type}, Size: ${data.size} bytes.`;
        } else {
            uploadStatus.textContent = "Upload failed!";
        }
    } catch (error) {
        uploadStatus.textContent = `Upload error: ${error.message}`;
    }
    uploadRecBtn.disabled = true;
});
