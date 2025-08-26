// ==== Day 3/4: Text-to-Speech using Murf ====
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

// ==== Day 5: Record and playback voice ====
const startRecBtn = document.getElementById('startRecBtn');
const stopRecBtn = document.getElementById('stopRecBtn');
const uploadRecBtn = document.getElementById('uploadRecBtn');
const recordedAudioContainer = document.getElementById('recordedAudioContainer');
const recordedAudio = document.getElementById('recordedAudio');
const uploadStatus = document.getElementById('uploadStatus');

let mediaRecorder;
let audioChunks = [];
let recordedBlob;

startRecBtn.onclick = async () => {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        alert('Audio recording not supported in this browser.');
        return;
    }
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    audioChunks = [];
    mediaRecorder = new MediaRecorder(stream);
    mediaRecorder.start();

    mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
    mediaRecorder.onstop = () => {
        recordedBlob = new Blob(audioChunks, { type: 'audio/webm' });
        recordedAudio.src = URL.createObjectURL(recordedBlob);
        recordedAudioContainer.style.display = "block";
        uploadRecBtn.disabled = false;
        stopRecBtn.disabled = true;
        startRecBtn.disabled = false;
    }
    startRecBtn.disabled = true;
    stopRecBtn.disabled = false;
    uploadRecBtn.disabled = true;
    uploadStatus.textContent = '';
    recordedAudioContainer.style.display = "none";
};

stopRecBtn.onclick = () => {
    if (mediaRecorder && mediaRecorder.state === "recording") {
        mediaRecorder.stop();
    }
};

// ==== Day 5: Upload audio to backend ====
uploadRecBtn.onclick = async () => {
    if (!recordedBlob) {
        uploadStatus.textContent = 'No recording to upload.';
        return;
    }
    uploadStatus.textContent = 'Uploading audio...';
    const formData = new FormData();
    formData.append('file', recordedBlob, `recording_${Date.now()}.webm`);
    try {
        const res = await fetch('http://localhost:8000/upload-audio/', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        if (data.filename) {
            uploadStatus.textContent = "Uploaded! File: " + data.filename;
        } else {
            uploadStatus.textContent = "Error uploading audio.";
        }
    } catch (err) {
        uploadStatus.textContent = `Error: ${err.message}`;
    }
};

// ==== Day 6: Transcription for any recorded audio ====
const transcriptionStatus = document.getElementById('transcriptionStatus');
const transcriptionText = document.getElementById('transcriptionText');

recordedAudio.onplay = async () => {
    // Optionally: auto-transcribe on play
};

recordedAudio.onpause = () => { };

recordedAudio.onended = () => { };

// Manual button for transcription (you can add a button if you want)
async function transcribeAudio(blob) {
    transcriptionStatus.textContent = "Transcribing...";
    const formData = new FormData();
    formData.append('file', blob, "audio2transcribe.webm");
    try {
        const response = await fetch("http://localhost:8000/transcribe/file", {
            method: "POST",
            body: formData
        });
        const data = await response.json();
        if (data.transcription) {
            transcriptionText.value = data.transcription;
            transcriptionStatus.textContent = "Done!";
        } else {
            transcriptionStatus.textContent = "Error transcribing audio!";
            transcriptionText.value = '';
        }
    } catch (err) {
        transcriptionStatus.textContent = `Error: ${err.message}`;
        transcriptionText.value = '';
    }
}

// Auto-transcribe as soon as the user records something:
recordedAudio.oncanplay = () => {
    // Auto-transcribe recorded audio
    transcribeAudio(recordedBlob);
};

// ==== Day 7: Echo Bot v2 - Murf Voice Repeat! ====
const echoMurfBtn = document.getElementById('echoMurfBtn');
const echoMurfStatus = document.getElementById('echoMurfStatus');
const echoAudioContainer = document.getElementById('echoAudioContainer');
const echoAudio = document.getElementById('echoAudio');

// Enable when there's a recording
recordedAudio.oncanplay = () => {
    echoMurfBtn.disabled = false;
    transcribeAudio(recordedBlob);
};

echoMurfBtn.onclick = async () => {
    if (!recordedBlob) return;
    echoMurfStatus.textContent = "Sending to Echo (Murf)...";
    echoAudioContainer.style.display = "none";
    const formData = new FormData();
    formData.append('file', recordedBlob, `echo_${Date.now()}.webm`);
    try {
        const response = await fetch("http://localhost:8000/tts/echo", {
            method: "POST",
            body: formData
        });
        const data = await response.json();
        if (data.audioUrl) {
            echoAudio.src = data.audioUrl;
            echoAudioContainer.style.display = "block";
            echoMurfStatus.textContent = "Murf voice reply ready!";
        } else {
            echoMurfStatus.textContent = data.error || "Error in Echo TTS";
            echoAudioContainer.style.display = "none";
        }
    } catch (err) {
        echoMurfStatus.textContent = `Error: ${err.message}`;
    }
};

// ==== Day 9: Talk to the LLM with your voice (Full pipeline) ====
const startLLMRecBtn = document.getElementById('startLLMRecBtn');
const stopLLMRecBtn = document.getElementById('stopLLMRecBtn');
const llmResponseStatus = document.getElementById('llmResponseStatus');
const llmResponseAudioContainer = document.getElementById('llmResponseAudioContainer');
const llmResponseAudio = document.getElementById('llmResponseAudio');
const llmResponseTranscription = document.getElementById('llmResponseTranscription');

let llmMediaRecorder;
let llmAudioChunks = [];
let llmRecordedBlob;

startLLMRecBtn.onclick = async () => {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        alert('Your browser does not support audio recording.');
        return;
    }
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        llmMediaRecorder = new MediaRecorder(stream);
        llmAudioChunks = [];
        llmMediaRecorder.start();

        llmMediaRecorder.ondataavailable = e => llmAudioChunks.push(e.data);
        llmMediaRecorder.onstop = () => {
            llmRecordedBlob = new Blob(llmAudioChunks, { type: 'audio/webm' });
            stopLLMRecBtn.disabled = true;
            startLLMRecBtn.disabled = false;
            llmResponseStatus.textContent = "Recording stopped. Sending to AI...";
            sendLLMAudio(llmRecordedBlob);
        };

        startLLMRecBtn.disabled = true;
        stopLLMRecBtn.disabled = false;
        llmResponseStatus.textContent = '';
        llmResponseAudioContainer.style.display = 'none';
        llmResponseAudio.src = '';
        llmResponseTranscription.value = '';
    } catch (err) {
        alert("Recording error: " + err.message);
    }
};

stopLLMRecBtn.onclick = () => {
    if (llmMediaRecorder && llmMediaRecorder.state === "recording") {
        llmMediaRecorder.stop();
    }
};

async function sendLLMAudio(blob) {
    const formData = new FormData();
    formData.append('file', blob, `llm_audio_${Date.now()}.webm`);
    try {
        const response = await fetch('http://localhost:8000/llm/query/audio', {
            method: 'POST',
            body: formData
        });
        const data = await response.json();
        if (data.audioUrl) {
            llmResponseAudio.src = data.audioUrl;
            llmResponseAudioContainer.style.display = 'block';
            llmResponseStatus.textContent = 'Here is the AI response in Murf voice!';
            llmResponseTranscription.value = data.transcription || '';
            llmResponseAudio.play();
        } else {
            llmResponseStatus.textContent = 'No audio returned from AI.';
            llmResponseTranscription.value = data.transcription || '';
        }
    } catch (err) {
        llmResponseStatus.textContent = `Error: ${err.message}`;
        llmResponseTranscription.value = '';
    }
}

// ==== Make sure to enable/disable buttons and audio containers precisely in all flows! ====

