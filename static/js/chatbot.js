// Medicare Hospital Management System - Chatbot JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const chatbotWidget = document.getElementById('chatbotWidget');
    const chatbotHeader = document.getElementById('chatbotHeader');
    const chatbotBody = document.getElementById('chatbotBody');
    const chatbotMessages = document.getElementById('chatbotMessages');
    const chatbotInput = document.getElementById('chatbotInput');
    const chatbotSend = document.getElementById('chatbotSend');
    const chatbotToggle = document.getElementById('chatbotToggle');
    
    // Initially hide the chatbot body
    chatbotBody.style.display = 'none';
    
    // Toggle chatbot visibility
    chatbotHeader.addEventListener('click', function() {
        if (chatbotBody.style.display === 'none') {
            chatbotBody.style.display = 'flex';
            chatbotToggle.innerHTML = '<i class="fas fa-chevron-up"></i>';
        } else {
            chatbotBody.style.display = 'none';
            chatbotToggle.innerHTML = '<i class="fas fa-chevron-down"></i>';
        }
    });
    
    // Send message function
    function sendMessage() {
        const message = chatbotInput.value.trim();
        
        if (message) {
            // Add user message to chat
            addMessage(message, 'user-message');
            
            // Clear input
            chatbotInput.value = '';
            
            // Send message to backend
            fetch('/api/chatbot', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message }),
            })
            .then(response => response.json())
            .then(data => {
                // Add bot response to chat
                addMessage(data.response, 'bot-message');
            })
            .catch(error => {
                console.error('Error:', error);
                addMessage('Sorry, I encountered an error. Please try again later.', 'bot-message');
            });
        }
    }
    
    // Add message to chat
    function addMessage(message, className) {
        const messageElement = document.createElement('div');
        messageElement.className = `message ${className}`;
        
        const messageContent = document.createElement('p');
        messageContent.textContent = message;
        
        messageElement.appendChild(messageContent);
        chatbotMessages.appendChild(messageElement);
        
        // Scroll to bottom
        chatbotMessages.scrollTop = chatbotMessages.scrollHeight;
    }
    
    // Send message on button click
    chatbotSend.addEventListener('click', sendMessage);
    
    // Send message on Enter key
    chatbotInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
});
