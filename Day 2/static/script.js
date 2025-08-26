document.getElementById('ttsForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const text = document.getElementById('text').value;
    const voice_id = document.getElementById('voice').value;
    const resultDiv = document.getElementById('result');
    
    if (!text.trim()) {
        showResult('Please enter some text to convert!', 'error');
        return;
    }
    
    // Show loading
    showResult('🔄 Generating speech... Please wait!', 'info');
    
    try {
        const response = await fetch('/synthesize', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                text: text,
                voice_id: voice_id
            })
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            showResult(`
                <h3>✅ Speech Generated Successfully!</h3>
                <p><strong>Text:</strong> ${data.text}</p>
                <p><strong>Voice:</strong> ${data.voice_id}</p>
                <p><strong>Audio URL:</strong> <a href="${data.audio_url}" target="_blank">Download Audio</a></p>
                <audio controls>
                    <source src="${data.audio_url}" type="audio/mpeg">
                    Your browser does not support the audio element.
                </audio>
            `, 'success');
        } else {
            showResult(`❌ Error: ${data.detail || 'Unknown error occurred'}`, 'error');
        }
        
    } catch (error) {
        showResult(`❌ Network Error: ${error.message}`, 'error');
    }
});

function showResult(message, type) {
    const resultDiv = document.getElementById('result');
    resultDiv.innerHTML = message;
    resultDiv.className = `result ${type}`;
    resultDiv.style.display = 'block';
}

// Day 1 compatibility
document.addEventListener('DOMContentLoaded', function() {
    const alertBtn = document.querySelector("#alertBtn");
    if (alertBtn) {
        alertBtn.addEventListener("click", function() {
            alert("Day 1 Completed !");
        });
    }
});
