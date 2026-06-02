// Dynamic SOP Assistant for Company Usage
let isTyping = false;
let currentUser = 'Employee';
let chatHistory = [];
let availableSOPs = [];

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 SOP Assistant initialized for company use');
    initializeAll();
});

async function initializeAll() {
    setupNavigation();
    await loadSOPs();
    setupSOPs();
    setupChat();
    setupContactForm();
    setupQuickActions();
    await checkSystemStatus();
    showCompanyWelcome();
}

// Load SOPs dynamically from backend
async function loadSOPs() {
    try {
        console.log('📋 Loading SOPs from backend...');
        const response = await fetch('/api/sops');
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        availableSOPs = data.sops;
        console.log(`✅ Loaded ${availableSOPs.length} SOPs:`, availableSOPs);
        
        renderSOPs();
        
    } catch (error) {
        console.error('❌ Error loading SOPs:', error);
        showNotification('Failed to load SOPs. Please refresh the page.', 'error');
        renderFallbackSOPs();
    }
}

// Render SOPs dynamically
function renderSOPs() {
    const sopList = document.getElementById('sopList');
    if (!sopList) return;
    
    if (availableSOPs.length === 0) {
        sopList.innerHTML = `
            <div class="no-sops">
                <i class="fas fa-exclamation-triangle"></i>
                <span>No SOPs found. Run generate_sop.py to create SOPs.</span>
            </div>
        `;
        return;
    }
    
    sopList.innerHTML = availableSOPs.map(sop => `
        <div class="sop-item" data-sop="${sop.id}" data-content="${sop.purpose}">
            <i class="${sop.icon}"></i>
            <span>${sop.name}</span>
        </div>
    `).join('');
    
    // Re-attach event listeners
    setupSOPEventListeners();
}

// Fallback SOPs if backend fails
function renderFallbackSOPs() {
    const sopList = document.getElementById('sopList');
    if (!sopList) return;
    
    sopList.innerHTML = `
        <div class="no-sops">
            <i class="fas fa-exclamation-triangle"></i>
            <span>Backend not available. Please start the server with: python main.py</span>
        </div>
    `;
}

// Setup SOP event listeners
function setupSOPEventListeners() {
    const sopItems = document.querySelectorAll('.sop-item');
    
    sopItems.forEach(item => {
        item.addEventListener('click', function() {
            const sopId = this.getAttribute('data-sop');
            const sopName = this.querySelector('span').textContent;
            
            console.log('📋 SOP clicked:', sopName);
            
            // Remove active state from all items
            sopItems.forEach(sop => sop.classList.remove('active'));
            
            // Add active state to clicked item
            this.classList.add('active');
            
            // Add click animation
            this.style.transform = 'scale(0.95)';
            setTimeout(() => {
                this.style.transform = 'scale(1)';
            }, 150);
            
            // Update details panel
            updateDetailsPanel(sopId, sopName);
            
            // Track usage
            trackSOPUsage(sopName);
            
            // Show notification
            showNotification(`Viewing ${sopName} procedure`, 'success');
        });
    });
}

const quickActionSOPMap = {
    "apply_leave": { id: "sop_leave", name: "Leave Application Process" },
    "expense_claim": { id: "sop_expense", name: "Expense Claim Process" }
};
function triggerQuickAction(actionKey) {
    const config = quickActionSOPMap[actionKey];
    if (!config) return;

    const { id, name } = config;

    // Show the SOP in the details panel
    updateDetailsPanel(id, name);

    // Ask the bot as if user typed the question
    askSOPQuestion(name);
}

// Update details panel with dynamic SOP info
function updateDetailsPanel(sopId, sopName) {
    const detailsContent = document.getElementById('detailsContent');
    if (!detailsContent) return;
    
    const sop = availableSOPs.find(s => s.id === sopId);
    if (!sop) return;
    
    window.currentSOP = sopId;  // Track the currently selected SOP globally

    detailsContent.innerHTML = `
        <div class="sop-details">
            <div class="sop-header">
                <div class="sop-title">
                    <i class="${sop.icon}"></i>
                    <h4>${sopName}</h4>
                </div>
                <div class="sop-status">
                    <span class="status-badge active">Active</span>
                </div>
            </div>
            
            <div class="sop-info">
                <div class="info-row">
                    <strong>Purpose:</strong> ${sop.purpose}
                </div>
                <div class="info-row">
                    <strong>File:</strong> ${sop.filename}
                </div>
                <div class="info-row">
                    <strong>Last Updated:</strong> ${new Date().toLocaleDateString()}
                </div>
            </div>
            
            <div class="sop-actions">
                <button class="action-btn primary" onclick="askSOPQuestion('${sopName}')">
                    <i class="fas fa-comment"></i>
                    Ask Questions
                </button>
                <button class="action-btn secondary" onclick="viewSOPSteps('${sopId}')">
                    <i class="fas fa-list-ol"></i>
                    View Process Steps
                </button>
                <button class="action-btn secondary" onclick="downloadSOP('${sopId}')">
                    <i class="fas fa-download"></i>
                    Download PDF
                </button>
            </div>
        </div>
    `;
}

// Navigation functionality
function setupNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    const sections = document.querySelectorAll('.content-section');

    navItems.forEach(item => {
        item.addEventListener('click', function(e) {
            e.preventDefault();
            const targetSection = this.getAttribute('data-section');
            
            console.log(' Navigating to:', targetSection);
            
            // Update active states
            navItems.forEach(nav => nav.classList.remove('active'));
            sections.forEach(section => section.classList.remove('active'));
            
            this.classList.add('active');
            document.getElementById(targetSection).classList.add('active');
            
            // Show message based on section
            if (targetSection === 'about') {
                showNotification('Learn about our SOP system capabilities', 'info');
            } else if (targetSection === 'services') {
                showNotification('Explore our available services', 'info');
            } else if (targetSection === 'contact') {
                showNotification('Get support from our team', 'info');
            }
        });
    });
}

// SOP functionality
function setupSOPs() {
    const searchInput = document.getElementById('sopSearch');
    
    if (searchInput) {
        searchInput.addEventListener('input', function(e) {
            const searchTerm = e.target.value.toLowerCase();
            console.log(' Searching for:', searchTerm);
            
            const sopItems = document.querySelectorAll('.sop-item');
            sopItems.forEach(item => {
                const text = item.textContent.toLowerCase();
                if (text.includes(searchTerm)) {
                    item.style.display = 'flex';
                    item.style.opacity = '1';
                } else {
                    item.style.display = 'none';
                    item.style.opacity = '0';
                }
            });
        });
    }
}

// Chat functionality
function setupChat() {
    const chatInput = document.getElementById('chatInput');
    const sendBtn = document.getElementById('sendBtn');

    if (!chatInput || !sendBtn) {
        console.error('Chat elements not found');
        return;
    }

    // Send button click
    sendBtn.addEventListener('click', function(e) {
        e.preventDefault();
        handleSendMessage();
    });

    // Enter key press
    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    });
}

// Handle message sending
function handleSendMessage() {
    const chatInput = document.getElementById('chatInput');
    const message = chatInput.value.trim();
    
    if (message && !isTyping) {
        console.log('📤 Sending message:', message);
        
        // Add user message to chat
        addChatMessage(message, true);
        
        // Clear input immediately
        chatInput.value = '';
        
        // Re-enable input
        chatInput.disabled = false;
        chatInput.focus();
        
        // Send to backend
        sendToCompanyBackend(message);
        
        // Track for analytics
        trackChatInteraction(message);
    }
}

// Add message to chat
function addChatMessage(content, isUser = false) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
    
    const avatar = isUser ? 'fas fa-user' : 'fas fa-robot';
    const time = new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
    
    // Format content for better step-by-step display
    let formattedContent = content;
    if (!isUser) {
        // Convert markdown-style formatting to HTML
        formattedContent = content
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\n/g, '<br>')
            .replace(/^(\d+)\.\s*(.*)$/gm, '<div class="step-item"><strong>Step $1:</strong> $2</div>')
            .replace(/^•\s*(.*)$/gm, '<div class="tip-item">• $1</div>')
            .replace(/^-\s*(.*)$/gm, '<div class="tip-item">- $1</div>');
    }
    
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <i class="${avatar}"></i>
        </div>
        <div class="message-content">${formattedContent}</div>
        <div class="message-time">${time}</div>
    `;
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    // Add animation
    messageDiv.style.opacity = '0';
    messageDiv.style.transform = 'translateY(20px)';
    setTimeout(() => {
        messageDiv.style.opacity = '1';
        messageDiv.style.transform = 'translateY(0)';
    }, 100);
}
// Typewriter effect for bot messages
function typewriterEffect(fullText, speed = 0) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot-message';
    
    const time = new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
    
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-robot"></i>
        </div>
        <div class="message-content"></div>
        <div class="message-time">${time}</div>
    `;
    
    chatMessages.appendChild(messageDiv);
    
    const contentDiv = messageDiv.querySelector('.message-content');
    let index = 0;
    let currentText = '';
    
    function type() {
        if (index < fullText.length) {
            currentText += fullText.charAt(index);
            
            // Format the content as we type
            let formattedText = currentText
                .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                .replace(/\n/g, '<br>')
                .replace(/^(\d+)\.\s*(.*)$/gm, '<div class="step-item"><strong>Step $1:</strong> $2</div>');
            
            contentDiv.innerHTML = formattedText;
            chatMessages.scrollTop = chatMessages.scrollHeight;
            
            index++;
            setTimeout(type, speed);
        }
    }
    
    // Add entrance animation
    messageDiv.style.opacity = '0';
    messageDiv.style.transform = 'translateY(20px)';
    setTimeout(() => {
        messageDiv.style.opacity = '1';
        messageDiv.style.transform = 'translateY(0)';
        type();
    }, 100);
}


// Send to backend with enhanced error handling
async function sendToCompanyBackend(message) {
    if (isTyping) return;
    
    isTyping = true;
    showTypingIndicator();
    
    // Disable input while processing
    const chatInput = document.getElementById('chatInput');
    const sendBtn = document.getElementById('sendBtn');
    if (chatInput) chatInput.disabled = true;
    if (sendBtn) sendBtn.disabled = true;
    
    try {
        // Add timeout to prevent hanging requests
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 30000); // 30 second timeout
        
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message }),
            signal: controller.signal
        });
        
        clearTimeout(timeoutId);
        
        if (!response.ok) {
            if (response.status === 500) {
                throw new Error('Server error: Please check if the system is properly initialized');
            } else if (response.status === 404) {
                throw new Error('Service not found: Please ensure the backend is running');
            } else {
                throw new Error(`Server error: ${response.status}`);
            }
        }
        
        const data = await response.json();
        removeTypingIndicator();
        
        if (data.reply) {
            // Use typewriter effect for better UX
            typewriterEffect(data.reply, 10);
        } else {
            addChatMessage('❌ No response received from the server.', false);
        }

        
    } catch (error) {
        console.error('❌ Backend error:', error);
        removeTypingIndicator();
        
        let errorMessage = '🚫 I\'m having trouble connecting to the server. ';
        
        if (error.name === 'AbortError') {
            errorMessage += 'The request timed out. Please try again.';
        } else if (error.message.includes('fetch')) {
            errorMessage += 'Please make sure the backend is running (python main.py) and try again.';
        } else {
            errorMessage += error.message;
        }
        
        addChatMessage(errorMessage, false);
        
        // Show system status
        checkSystemStatus();
        
    } finally {
        isTyping = false;
        
        // Re-enable input after response
        if (chatInput) {
            chatInput.disabled = false;
            chatInput.focus();
        }
        if (sendBtn) sendBtn.disabled = false;
    }
}

// Check system status
async function checkSystemStatus() {
    try {
        const response = await fetch('/health');
        const status = await response.json();
        
        const statusDot = document.getElementById('systemStatus');
        const statusText = document.getElementById('systemStatusText');
        
        if (status.status === 'healthy') {
            if (statusDot) {
                statusDot.className = 'status-dot online';
            }
            if (statusText) {
                statusText.textContent = 'Online';
            }
            showNotification('System is healthy and ready', 'success');
        } else {
            if (statusDot) {
                statusDot.className = 'status-dot offline';
            }
            if (statusText) {
                statusText.textContent = 'Issues Detected';
            }
            showNotification('System issues detected. Some features may not work properly.', 'warning');
        }
    } catch (error) {
        console.error('Failed to check system status:', error);
        const statusDot = document.getElementById('systemStatus');
        const statusText = document.getElementById('systemStatusText');
        
        if (statusDot) {
            statusDot.className = 'status-dot offline';
        }
        if (statusText) {
            statusText.textContent = 'Offline';
        }
        showNotification('Unable to check system status', 'error');
    }
}

// Typing indicator
function showTypingIndicator() {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message bot-message typing';
    typingDiv.id = 'typing-indicator';
    
    typingDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-robot"></i>
        </div>
        <div class="message-content">
            <span class="typing-text">Analyzing your request...</span>
            <div class="typing-dots">
                <span></span><span></span><span></span>
            </div>
        </div>
    `;
    
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeTypingIndicator() {
    const typingDiv = document.getElementById('typing-indicator');
    if (typingDiv) {
        typingDiv.remove();
    }
}

// Contact form
function setupContactForm() {
    const contactForm = document.getElementById('contactForm');
    
    if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const name = this.querySelector('input[type="text"]').value;
            const email = this.querySelector('input[type="email"]').value;
            const message = this.querySelector('textarea').value;
            
            if (!name || !email || !message) {
                showNotification('Please fill in all required fields', 'error');
                return;
            }
            
            showNotification('Sending your message...', 'info');
            
            setTimeout(() => {
                showNotification('Thank you! Your message has been sent to our support team.', 'success');
                this.reset();
            }, 2000);
        });
    }
}

// Quick actions
function setupQuickActions() {
    // ASK QUESTION - Uses only the selected SOP content
    window.askSOPQuestion = async function(sopName) {
        const sopId = window.currentSOP;
        
        if (!sopId) {
            showNotification('Please select an SOP first', 'warning');
            return;
        }
        
        showNotification('Generating summary...', 'info');
        
        // Switch to home/chat section
        document.querySelectorAll('.nav-item').forEach(nav => nav.classList.remove('active'));
        document.querySelectorAll('.content-section').forEach(section => section.classList.remove('active'));
        document.querySelector('[data-section="home"]').classList.add('active');
        document.getElementById('home').classList.add('active');
        
        // Add user message to chat
        addChatMessage(`Tell me about ${sopName}`, true);
        
        // Show typing indicator
        showTypingIndicator();
        
        try {
            const response = await fetch('/api/ask_sop', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ sop_id: sopId })
            });
            
            if (!response.ok) throw new Error('Failed to get SOP summary');
            
            const data = await response.json();
            removeTypingIndicator();
            
            if (data.reply) {
                // Use typewriter effect for response
                typewriterEffect(data.reply);
            }
            
        } catch (error) {
            console.error('Error:', error);
            removeTypingIndicator();
            addChatMessage('Sorry, I could not load the summary. Please try again.', false);
        }
    };
}


// Quick question function
function askQuestion(question) {
    askSOPQuestion(question.replace('How do I ', '').replace('?', ''));
}

// Notification system
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-${getNotificationIcon(type)}"></i>
            <span>${message}</span>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.classList.add('show');
    }, 100);
    
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 4000);
}

function getNotificationIcon(type) {
    const icons = {
        success: 'check-circle',
        error: 'exclamation-circle',
        info: 'info-circle',
        warning: 'exclamation-triangle'
    };
    return icons[type] || 'info-circle';
}

// Show company welcome message
function showCompanyWelcome() {
    setTimeout(() => {
        showNotification('Welcome to Sisco Company SOP Assistant!', 'success');
    }, 1000);
}

// Track usage
function trackSOPUsage(sopName) {
    console.log(`📊 SOP Accessed: ${sopName} by ${currentUser} at ${new Date().toISOString()}`);
}

function trackChatInteraction(message) {
    console.log(` Chat Interaction: ${message} by ${currentUser} at ${new Date().toISOString()}`);
}

// ----- PROCESS STEPS MODAL (FIXED) -----

// Show SOP steps in modal
function viewSOPSteps(sopId) {
    console.log('📋 Loading process steps for:', sopId);
    
    fetch(`/api/steps/${encodeURIComponent(sopId)}`)
        .then(res => {
            if (!res.ok) throw new Error(`Steps not found (status ${res.status})`);
            return res.json();
        })
        .then(data => {
            if (!data.steps) {
                showNotification("Steps not available for this SOP.", 'error');
                return;
            }

            // Get the modal elements from HTML
            const stepsModal = document.getElementById('stepsModal');
            const stepsText = document.getElementById('stepsText');
            
            if (!stepsModal || !stepsText) {
                console.error('Modal elements not found!');
                showNotification('Modal display error. Please refresh.', 'error');
                return;
            }

            // Populate modal with formatted text
            stepsText.innerHTML = data.steps.replace(/\n/g, "<br>");
            
            // Show modal
            stepsModal.style.display = "flex";
            document.body.classList.add('modal-open');
            
            showNotification('Process steps loaded successfully', 'success');
        })
        .catch(err => {
            console.error('Error loading steps:', err);
            showNotification("Failed to load process steps.", 'error');
        });
}

// Close modal when clicking close button or outside modal
document.addEventListener('click', function (e) {
    const modal = document.getElementById('stepsModal');
    if (!modal) return;
    
    // Close if clicking the close button or clicking outside the modal content
    if (e.target.classList.contains('close-steps') || e.target.id === 'stepsModal') {
        modal.style.display = 'none';
        document.body.classList.remove('modal-open');
    }
});

// ----- PDF DOWNLOAD (FIXED) -----

// Download SOP as PDF
function downloadSOP(sopId) {
    console.log('📥 Downloading PDF for:', sopId);
    showNotification('Preparing PDF download...', 'info');
    
    // Trigger backend PDF download endpoint
    const url = `/download_pdf/${encodeURIComponent(sopId)}`;
    
    // Create temporary anchor element to trigger download
    const a = document.createElement('a');
    a.href = url;
    a.download = `${sopId}.pdf`; // Suggest filename
    a.style.display = 'none';
    
    document.body.appendChild(a);
    a.click();
    
    // Cleanup
    setTimeout(() => {
        document.body.removeChild(a);
        showNotification('PDF download started!', 'success');
    }, 100);
}
