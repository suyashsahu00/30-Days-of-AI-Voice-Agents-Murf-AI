<<<<<<< HEAD
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('ttsForm');
    const textInput = document.getElementById('textInput');
    const generateBtn = document.getElementById('generateBtn');
    const status = document.getElementById('status');
    const audioContainer = document.getElementById('audioContainer');
    const audioPlayer = document.getElementById('audioPlayer');

    // Day 2 API endpoint URL (assuming it runs on port 8000)
    const API_BASE_URL = 'http://localhost:8000';

    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const text = textInput.value.trim();
        if (!text) {
            showStatus('Please enter some text to convert to speech.', 'error');
            return;
        }

        // Show loading state
        generateBtn.disabled = true;
        generateBtn.textContent = '🔄 Generating Audio...';
        showStatus('Generating audio, please wait...', 'loading');
        audioContainer.classList.remove('show');

        try {
            // Call the Day 2 test API endpoint first to verify integration
            const response = await fetch(`${API_BASE_URL}/test-synthesize`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: text,
                    voice_id: 'en-US-natalie'
                })
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            
            if (data.success && data.audio_url) {
                // Set the audio source and show the player
                audioPlayer.src = data.audio_url;
                audioContainer.classList.add('show');
                showStatus(`✅ Audio generated successfully! Voice: ${data.voice_id}`, 'success');
                
                // Auto-play the audio (optional)
                try {
                    await audioPlayer.play();
                } catch (playError) {
                    console.log('Auto-play prevented by browser:', playError);
                    showStatus(`✅ Audio generated successfully! Click play to listen. Voice: ${data.voice_id}`, 'success');
                }
            } else if (data.success) {
                // Handle test endpoint response (no audio_url)
                showStatus(`✅ Integration test successful! Message: ${data.message}`, 'success');
                console.log('Test response:', data);
            } else {
                throw new Error('Invalid response from server');
            }

        } catch (error) {
            console.error('Error generating audio:', error);
            showStatus(`❌ Error: ${error.message}`, 'error');
        } finally {
            // Reset button state
            generateBtn.disabled = false;
            generateBtn.textContent = '🎤 Generate Audio';
        }
    });

    function showStatus(message, type) {
        status.textContent = message;
        status.className = `status ${type}`;
        status.style.display = 'block';
    }

    // Add some sample text for testing
    textInput.placeholder = "Hello! This is my Day 3 Murf AI challenge! I'm integrating the Day 1 client with the Day 2 API endpoint.";
});
=======
document.addEventListener('DOMContentLoaded', function() {
    alert("Hello World");
});
>>>>>>> 4229cb49e7d29e079cc115799c347cd937483f6c
