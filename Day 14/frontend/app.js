class VoiceAgentUI {
    constructor() {
        this.API_BASE = 'http://localhost:8000';
        this.mediaRecorder = null;
        this.audioChunks = [];
        this.isRecording = false;
        this.isProcessing = false;
        this.sessionId = this.getOrCreateSessionId();

        // UI Links
        this.recordBtn = document.getElementById('recordBtn');
        this.status = document.getElementById('status');
        this.chatHistory = document.getElementById('chatHistory');
        this.audioPlayback = document.getElementById('audioPlayback');
        document.getElementById('sessionId').textContent = "Session: " + this.sessionId;

        // Events
        this.recordBtn.addEventListener('click', () => this.toggleRecording());
        this.audioPlayback.addEventListener('ended', () => {
            setTimeout(() => {
                if (!this.isRecording && !this.isProcessing) this.startRecording();
            }, 800);
        });

        this.loadChatHistory();
        this.setStatus("Ready to talk!");
    }

    getOrCreateSessionId() {
        const urlParams = new URLSearchParams(window.location.search);
        let sessionId = urlParams.get('session_id');
        if (!sessionId) {
            sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            const url = new URL(window.location);
            url.searchParams.set('session_id', sessionId);
            window.history.replaceState({}, '', url);
        }
        return sessionId;
    }

    setStatus(msg) {
        this.status.textContent = msg;
    }

    async loadChatHistory() {
        try {
            const resp = await fetch(`${this.API_BASE}/agent/chat/${this.sessionId}/history`);
            if (resp.ok) {
                const data = await resp.json();
                this.renderChatHistory(data.history);
            }
        } catch (e) {
            this.setStatus("Couldn't load history.");
        }
    }

    renderChatHistory(history) {
        this.chatHistory.innerHTML = '';
        if (history.length === 0) {
            this.setStatus("Let's start the conversation.");
        }
        history.forEach(msg => this.showMessage(msg.role, msg.content, msg.timestamp));
        this.chatHistory.scrollTop = this.chatHistory.scrollHeight;
    }

    showMessage(role, content, timestamp = null) {
        const div = document.createElement('div');
        div.className = `message ${role}-message`;
        div.innerHTML = `<div>${content}</div>`;
        if (timestamp) {
            const ts = document.createElement('div');
            ts.className = "timestamp";
            ts.textContent = new Date(timestamp).toLocaleTimeString();
            div.appendChild(ts);
        }
        this.chatHistory.appendChild(div);
        this.chatHistory.scrollTop = this.chatHistory.scrollHeight;
    }

    async toggleRecording() {
        if (this.isRecording) {
            this.stopRecording();
        } else {
            await this.startRecording();
        }
    }

    async startRecording() {
        if (this.isProcessing || this.isRecording) return;
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            this.mediaRecorder = new MediaRecorder(stream);
            this.audioChunks = [];
            this.mediaRecorder.ondataavailable = e => this.audioChunks.push(e.data);
            this.mediaRecorder.onstop = () => this.sendAudio();
            this.mediaRecorder.start();
            this.isRecording = true;
            this.updateRecordBtn();
            this.setStatus("Recording... (click to stop)");
        } catch (e) {
            this.setStatus("Microphone unavailable!");
        }
    }

    stopRecording() {
        if (this.mediaRecorder && this.isRecording) {
            this.mediaRecorder.stop();
            this.mediaRecorder.stream.getTracks().forEach(track => track.stop());
            this.isRecording = false;
            this.updateRecordBtn();
            this.setStatus("Processing audio...");
        }
    }

    async sendAudio() {
        this.isProcessing = true;
        this.updateRecordBtn();
        const audioBlob = new Blob(this.audioChunks, { type: 'audio/wav' });
        const formData = new FormData();
        formData.append('audio', audioBlob, 'voice.wav');
        try {
            const resp = await fetch(`${this.API_BASE}/agent/chat/${this.sessionId}`, {
                method: 'POST',
                body: formData,
            });
            const data = await resp.json();
            if (data.user_message) this.showMessage('user', data.user_message, new Date().toISOString());
            this.showMessage('assistant', data.assistant_response, new Date().toISOString());
            if (data.audio_base64) {
                this.playAudio(data.audio_base64);
            } else {
                alert(data.assistant_response);
            }
            this.setStatus("Ready for your next message!");
        } catch (e) {
            this.showMessage('assistant', "Sorry, something went wrong.", new Date().toISOString());
            alert("Network or server error!");
            this.setStatus("Cannot process audio right now.");
        } finally {
            this.isProcessing = false;
            this.updateRecordBtn();
        }
    }

    playAudio(base64) {
        this.audioPlayback.src = `data:audio/mp3;base64,${base64}`;
        this.audioPlayback.style.display = "none";
        this.audioPlayback.play();
        this.setStatus("Listening...");
    }

    updateRecordBtn() {
        if (this.isRecording) {
            this.recordBtn.textContent = "🛑 Stop";
            this.recordBtn.classList.add("recording");
        } else {
            this.recordBtn.textContent = "🎤 Start Talking";
            this.recordBtn.classList.remove("recording");
        }
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new VoiceAgentUI();
});
