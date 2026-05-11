const chatContainer = document.getElementById('chat-container');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const loader = document.getElementById('loader');

const API_URL = 'http://localhost:8000/query';

function appendMessage(role, text, disclaimer = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    const avatar = role === 'user' ? '👤' : '🤖';
    
    let html = `
        <div class="avatar">${avatar}</div>
        <div class="text-wrapper">
            <div class="text">${text}</div>
    `;
    
    if (disclaimer) {
        html += `
            <div class="disclaimer">
                ⚠️ [DISCLAIMER: This information could not be fully verified against source documents.]
            </div>
        `;
    }
    
    html += `</div>`;
    messageDiv.innerHTML = html;
    
    chatContainer.appendChild(messageDiv);
    
    // Smooth scroll to bottom
    setTimeout(() => {
        chatContainer.scrollTo({
            top: chatContainer.scrollHeight,
            behavior: 'smooth'
        });
    }, 100);
}

async function handleSend() {
    const query = userInput.value.trim();
    if (!query) return;

    // Clear input
    userInput.value = '';
    
    // Append user message
    appendMessage('user', query);
    
    // Show loader
    loader.style.display = 'flex';
    sendBtn.disabled = true;

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query: query })
        });

        if (!response.ok) {
            throw new Error('Server error');
        }

        const data = await response.json();
        
        // Append system message
        appendMessage('system', data.generation, data.disclaimer);

    } catch (error) {
        appendMessage('system', 'Sorry, I encountered an error while processing your request. Please make sure the backend is running.');
        console.error(error);
    } finally {
        loader.style.display = 'none';
        sendBtn.disabled = false;
    }
}

sendBtn.addEventListener('click', handleSend);

userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        handleSend();
    }
});
