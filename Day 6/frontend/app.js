// ---- Murf TTS ----
const form = document.getElementById('ttsForm');
const textInput = document.getElementById('textInput');
const statusDiv = document.getElementById('status');
const audioSection = document.getElementById('audioSection');
const audioPlayer = document.getElementById('audioPlayer');

form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const text = textInput.value.trim();
    if (!text) {
        statusDiv.textContent = "Please enter some text first!";
        return;
    }
    statusDiv.textContent = "Generating audio...";
    audioSection.style.display = "none";

    try {
        const res = await fetch("http://localhost:8000/api/generate-audio", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text })
        });
        const data = await res.json();
        if (data.audioUrl) {
            audioPlayer.src = data.audioUrl;
            audioSection.style.display = "block";
            statusDiv.textContent = "Audio ready!";
        } else {
            statusDiv.textContent = "Failed to generate audio.";
        }
    } catch (err) {
        statusDiv.textContent = `Error: ${err.message}`;
    }
});

// ---- Echo Bot + Transcription ----
const startRecBtn = document.getElementById('startRecBtn');
const stopRecBtn = document.getElementById('stopRecBtn');
const uploadRecBtn = document.getElementById('uploadRecBtn');
const recordedAudio = document.getElementById('recordedAudio');
const recordedAudioContainer = document.getElementById('recordedAudioContainer');
const uploadStatus = document.getElementById('uploadStatus');
const transcriptionStatus = document.getElementById('transcriptionStatus');
const transcriptionText = document.getElementById('transcriptionText');

let mediaRecorder, audioChunks = [], recordedBlob;

startRecBtn.addEventListener('click', async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);
    mediaRecorder.start();
    audioChunks = [];
    mediaRecorder.addEventListener('dataavailable', e => audioChunks.push(e.data));
    mediaRecorder.addEventListener('stop', () => {
        recordedBlob = new Blob(audioChunks, { type: 'audio/webm' });
        recordedAudio.src = URL.createObjectURL(recordedBlob);
        recordedAudioContainer.style.display = 'block';
        uploadRecBtn.disabled = false;
    });
    startRecBtn.disabled = true;
    stopRecBtn.disabled = false;
});

stopRecBtn.addEventListener('click', () => {
    mediaRecorder.stop();
    startRecBtn.disabled = false;
    stopRecBtn.disabled = true;
});

uploadRecBtn.addEventListener('click', async () => {
    uploadStatus.textContent = "Transcribing...";
    transcriptionText.value = "";
    const formData = new FormData();
    formData.append('file', recordedBlob, `recording_${Date.now()}.webm`);

    try {
        const res = await fetch("http://localhost:8000/transcribe/file", {
            method: "POST",
            body: formData
        });
        const data = await res.json();
        if (data.transcription) {
            transcriptionStatus.textContent = "Transcription:";
            transcriptionText.value = data.transcription;
        } else {
            transcriptionStatus.textContent = `Error: ${data.error}`;
        }
    } catch (err) {
        transcriptionStatus.textContent = `Error: ${err.message}`;
    }
});
