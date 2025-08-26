class VoiceAgentWithHistory {
    constructor() {
        this.API_BASE = 'http://localhost:8000';
        this.mediaRecorder = null;
        this.audioChunks = [];
        this.isRecording = false;
        this.isProcessing = false;
        this.sessionId = this.getOrCreateSessionId();
        
        this.initializeElements();
        this.setupEventListeners();
        this.updateUI();
        this.loadChatHistory();
    }
    
    initializeElements() {
        this.recordBtn = document.getElementById('recordBtn');
        this.clearHistoryBtn = document.getElementById('clearHistoryBtn');
        this.newSessionBtn = document.getElementById('newSessionBtn');
        this.status = document.getElementById('status');
        this.chatHistory = document.getElementById('chatHistory');
        this.audioPlayback = document.getElementById('audioPlayback');
        this.sessionIdDisplay = document.getElementById('sessionId');
    }
    
    setupEventListeners() {
        this.recordBtn.addEventListener('click', () => this.toggleRecording());
        this.clearHistoryBtn.addEventListener('click', () => this.clearChatHistory());
        this.newSessionBtn.addEventListener('click', () => this.createNewSession());
        
        // Auto-start recording when audio finishes playing
        this.audioPlayback.addEventListener('ended', () => {
            setTimeout(() => {
                if (!this.isRecording && !this.isProcessing) {
                    this.startRecording();
                }
            }, 1000); // 1 second delay before auto-recording
        });
    }
    
    getOrCreateSessionId() {
        const urlParams = new URLSearchParams(window.location.search);
        let sessionId = urlParams.get('session_id');
        
        if (!sessionId) {
            sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            this.updateUrlWithSessionId(sessionId);
        }
        
        return sessionId;
    }
    
    updateUrlWithSessionId(sessionId) {
        const url = new URL(window.location);
        url.searchParams.set('session_id', sessionId);
        window.history.replaceState({}, '', url);
    }
    
    updateUI() {
        this.sessionIdDisplay.textContent = this.sessionId;
    }
    
    async loadChatHistory() {
        try {
            const response = await fetch(`${this.API_BASE}/agent/chat/${this.sessionId}/history`);
            if (response.ok) {
                const data = await response.json();
                this.displayChatHistory(data.history);
            }
        } catch (error) {
            console.error('Error loading chat history:', error);
        }
    }
    
    displayChatHistory(history) {
        // Clear welcome message if history exists
        if (history.length > 0) {
            this.chatHistory.innerHTML = '';
        }
        
        history.forEach(message => {
            this.addMessageToUI(message.role, message.content, message.timestamp);
        });
        
        this.scrollToBottom();
    }
    
    addMessageToUI(role, content, timestamp = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}-message`;
        
        const contentDiv = document.createElement('div');
        contentDiv.textContent = content;
        messageDiv.appendChild(contentDiv);
        
        if (timestamp) {
            const timestampDiv = document.createElement('div');
            timestampDiv.className = 'timestamp';
            timestampDiv.textContent = new Date(timestamp).toLocaleTimeString();
            messageDiv.appendChild(timestampDiv);
        }
        
        this.chatHistory.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    scrollToBottom() {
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
        if (this.isProcessing) return;
        
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            
            this.mediaRecorder = new MediaRecorder(stream);
            this.audioChunks = [];
            
            this.mediaRecorder.ondataavailable = (event) => {
                this.audioChunks.push(event.data);
            };
            
            this.mediaRecorder.onstop = () => {
                this.sendAudioToAgent();
            };
            
            this.mediaRecorder.start();
            this.isRecording = true;
            
            this.updateRecordingUI(true);
            
        } catch (error) {
            console.error('Error starting recording:', error);
            this.updateStatus('Error: Could not access microphone');
        }
    }
    
    stopRecording() {
        if (this.mediaRecorder && this.isRecording) {
            this.mediaRecorder.stop();
            this.isRecording = false;
            this.updateRecordingUI(false);
            
            // Stop all audio tracks
            this.mediaRecorder.stream.getTracks().forEach(track => track.stop());
        }
    }
    
    updateRecordingUI(recording) {
        if (recording) {
            this.recordBtn.textContent = '🔴 Stop Recording';
            this.recordBtn.classList.add('recording');
            this.status.textContent = 'Recording... Click to stop';
            this.status.classList.add('recording');
        } else {
            this.recordBtn.textContent = '🎤 Start Recording';
            this.recordBtn.classList.remove('recording');
            this.status.textContent = 'Processing...';
            this.status.classList.remove('recording');
            this.status.classList.add('processing');
        }
    }
    

// ... rest of your code ...
async sendAudioToAgent() {
    this.isProcessing = true;
    this.recordBtn.disabled = true;

    try {
        const audioBlob = new Blob(this.audioChunks, { type: 'audio/wav' });
        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.wav');

        this.updateStatus('Processing your message...');

        const response = await fetch(`${this.API_BASE}/agent/chat/${this.sessionId}`, {
            method: 'POST',
            body: formData
        });
        if (!response.ok) throw new Error('Server/Network error');
        const data = await response.json();

        if (!data.user_message) {
            this.addMessageToUI('assistant', data.assistant_response, new Date().toISOString());
            if (data.audio_base64)
                await this.playAudioResponse(data.audio_base64);
            else
                alert(data.assistant_response);
            this.updateStatus("Sorry, AI couldn't understand you. Try again!");
            return;
        }

        // Regular scenario
        this.addMessageToUI('user', data.user_message, new Date().toISOString());
        this.addMessageToUI('assistant', data.assistant_response, new Date().toISOString());
        if (data.audio_base64) {
            await this.playAudioResponse(data.audio_base64);
        } else {
            alert(data.assistant_response);
        }
        this.updateStatus(`Ready to record (History: ${data.chat_history_length} messages)`);
    } catch (error) {
        this.addMessageToUI('assistant', "I'm having trouble connecting right now.", new Date().toISOString());
        alert("I'm having trouble connecting right now.");
        this.updateStatus("Error: Could not process audio");
        console.error('Error sending audio:', error);
    } finally {
        this.isProcessing = false;
        this.recordBtn.disabled = false;
        this.status.classList.remove('processing');
    }
}

    
    async playAudioResponse(audioBase64) {
        return new Promise((resolve) => {
            const audioData = `data:audio/mp3;base64,${audioBase64}`;
            this.audioPlayback.src = audioData;
            
            this.status.textContent = 'Playing response...';
            this.status.classList.add('playing');
            
            this.audioPlayback.onended = () => {
                this.status.classList.remove('playing');
                resolve();
            };
            
            this.audioPlayback.play();
        });
    }
    
    async clearChatHistory() {
        if (confirm('Are you sure you want to clear the chat history?')) {
            try {
                const response = await fetch(`${this.API_BASE}/agent/chat/${this.sessionId}`, {
                    method: 'DELETE'
                });
                
                if (response.ok) {
                    this.chatHistory.innerHTML = '<div class="welcome-message">👋 Chat history cleared! Start speaking to begin a new conversation!</div>';
                    this.updateStatus('Chat history cleared');
                }
            } catch (error) {
                console.error('Error clearing chat history:', error);
                this.updateStatus('Error clearing history');
            }
        }
    }
    
    createNewSession() {
        const newSessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
        this.sessionId = newSessionId;
        this.updateUrlWithSessionId(newSessionId);
        this.updateUI();
        this.chatHistory.innerHTML = '<div class="welcome-message">👋 New session started! Start speaking to begin our conversation!</div>';
        this.updateStatus('New session created - Ready to record');
    }
    
    updateStatus(message) {
        this.status.textContent = message;
    }
}

// Initialize the app when page loads
document.addEventListener('DOMContentLoaded', () => {
    new VoiceAgentWithHistory();
});
