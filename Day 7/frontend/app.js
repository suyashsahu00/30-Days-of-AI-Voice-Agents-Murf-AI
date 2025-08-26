// --------- Murf Manual TTS (Day 3/4) -----------
const form = document.getElementById('ttsForm');
const textInput = document.getElementById('textInput');
const statusDiv = document.getElementById('status');
const audioSection = document.getElementById('audioSection');
const audioPlayer = document.getElementById('audioPlayer');

form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const text = textInput.value.trim();
    if (!text) {
        statusDiv.textContent = "Please enter text!";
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
            statusDiv.textContent = "Audio generated!";
        } else {
            statusDiv.textContent = "Error generating audio.";
        }
    } catch (err) {
        statusDiv.textContent = `Error: ${err.message}`;
    }
});

// --------- Echo Bot v1 Upload/Playback (Day 5) -----------
const startRecBtn = document.getElementById('startRecBtn');
const stopRecBtn = document.getElementById('stopRecBtn');
const uploadRecBtn = document.getElementById('uploadRecBtn');
const recordedAudio = document.getElementById('recordedAudio');
const recordedAudioContainer = document.getElementById('recordedAudioContainer');
const uploadStatus = document.getElementById('uploadStatus');

let mediaRecorder, audioChunks = [], recordedBlob;

startRecBtn.onclick = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);
    mediaRecorder.start();
    audioChunks = [];

    mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
    mediaRecorder.onstop = () => {
        recordedBlob = new Blob(audioChunks, { type: 'audio/webm' });
        recordedAudio.src = URL.createObjectURL(recordedBlob);
        recordedAudioContainer.style.display = 'block';
        uploadRecBtn.disabled = false;
        echoMurfBtn.disabled = false;
    };

    startRecBtn.disabled = true;
    stopRecBtn.disabled = false;
    uploadRecBtn.disabled = true;
    uploadStatus.textContent = '';
    echoMurfStatus.textContent = '';
    echoAudioContainer.style.display = 'none';
};

stopRecBtn.onclick = () => {
    mediaRecorder.stop();
    startRecBtn.disabled = false;
    stopRecBtn.disabled = true;
};

uploadRecBtn.onclick = async () => {
    if (!recordedBlob) {
        uploadStatus.textContent = "No audio!";
        return;
    }
    uploadStatus.textContent = "Uploading...";
    const formData = new FormData();
    formData.append('file', recordedBlob, `recording_${Date.now()}.webm`);
    try {
        const res = await fetch("http://localhost:8000/upload-audio/", {
            method: "POST",
            body: formData
        });
        const data = await res.json();
        if (data.filename) {
            uploadStatus.textContent = `Uploaded: ${data.filename}, size ${data.size} bytes.`;
        } else {
            uploadStatus.textContent = "Upload failed!";
        }
    } catch (err) {
        uploadStatus.textContent = `Error: ${err.message}`;
    }
};

// --------- Transcription Only (Day 6) ----------
const transcriptionStatus = document.getElementById('transcriptionStatus');
const transcriptionText = document.getElementById('transcriptionText');

recordedAudio.onplay = () => {
    transcriptionStatus.textContent = '';
    transcriptionText.value = '';
};

uploadRecBtn.onclick = async () => {
    if (!recordedBlob) {
        uploadStatus.textContent = "No audio!";
        return;
    }
    // Save/upload
    uploadStatus.textContent = "Uploading...";
    const formData = new FormData();
    formData.append('file', recordedBlob, `recording_${Date.now()}.webm`);
    try {
        const uploadRes = await fetch("http://localhost:8000/upload-audio/", {
            method: "POST",
            body: formData
        });
        await uploadRes.json();
    } catch (err) {
        uploadStatus.textContent = `Upload error: ${err.message}`;
        return;
    }

    // Transcribe
    transcriptionStatus.textContent = "Transcribing...";
    transcriptionText.value = "";
    try {
        const transcribeRes = await fetch("http://localhost:8000/transcribe/file", {
            method: "POST",
            body: formData
        });
        const transData = await transcribeRes.json();
        if (transData.transcription) {
            transcriptionStatus.textContent = "Transcription:";
            transcriptionText.value = transData.transcription;
        } else {
            transcriptionStatus.textContent = `Error: ${transData.error}`;
        }
    } catch (err) {
        transcriptionStatus.textContent = `Error: ${err.message}`;
    }
};

// --------- Echo Bot v2: Audio --> Murf Voice Repeat! (Day 7) ----------
const echoMurfBtn = document.getElementById('echoMurfBtn');
const echoMurfStatus = document.getElementById('echoMurfStatus');
const echoAudio = document.getElementById('echoAudio');
const echoAudioContainer = document.getElementById('echoAudioContainer');

echoMurfBtn.onclick = async () => {
    if (!recordedBlob) {
        echoMurfStatus.textContent = "No recording available!";
        return;
    }
    echoMurfStatus.textContent = "Transcribing & generating echo voice...";
    echoAudioContainer.style.display = "none";
    const formData = new FormData();
    formData.append('file', recordedBlob, `echo_${Date.now()}.webm`);
    try {
        const res = await fetch("http://localhost:8000/tts/echo", {
            method: "POST",
            body: formData
        });
        const data = await res.json();
        if (data.audioUrl) {
            echoAudio.src = data.audioUrl;
            echoAudioContainer.style.display = "block";
            echoMurfStatus.textContent = "Here’s your voice in Murf style!";
        } else {
            echoMurfStatus.textContent = "No audio returned.";
        }
    } catch (err) {
        echoMurfStatus.textContent = `Error: ${err.message}`;
    }
};
