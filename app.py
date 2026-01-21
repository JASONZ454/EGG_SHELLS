<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Daybringer News</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
            color: white;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 20px;
            padding: 30px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            display: none; /* Hidden until login succeeds */
        }
        
        /* ── Login Screen ── */
        #loginScreen {
            position: fixed;
            inset: 0;
            background: rgba(15, 32, 39, 0.95);
            backdrop-filter: blur(12px);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 1000;
        }
        
        .login-box {
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.15);
            border-radius: 20px;
            padding: 40px 30px;
            width: 100%;
            max-width: 420px;
            text-align: center;
            box-shadow: 0 10px 40px rgba(0,0,0,0.5);
        }
        
        .login-title {
            font-size: 2.2rem;
            margin-bottom: 10px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }
        
        .login-subtitle {
            margin-bottom: 30px;
            opacity: 0.8;
        }
        
        .login-input {
            width: 100%;
            padding: 16px 20px;
            margin-bottom: 20px;
            border: 2px solid rgba(255,255,255,0.2);
            border-radius: 12px;
            background: rgba(255,255,255,0.08);
            color: white;
            font-size: 1.1rem;
            outline: none;
            text-align: center;
            letter-spacing: 2px;
        }
        
        .login-input:focus {
            border-color: #667eea;
        }
        
        .login-button {
            width: 100%;
            padding: 16px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            border: none;
            border-radius: 12px;
            color: white;
            font-size: 1.1rem;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.25s;
        }
        
        .login-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(102,126,234,0.4);
        }
        
        #loginError {
            color: #ff9999;
            margin-top: 15px;
            min-height: 20px;
        }

        /* Punishment screen */
        #punishmentScreen {
            position: fixed;
            inset: 0;
            background: #000;
            color: #ff4444;
            display: none;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            font-size: 3rem;
            font-weight: bold;
            text-align: center;
            z-index: 2000;
        }
        
        /* Main content styles */
        .header { text-align: center; margin-bottom: 30px; }
        .title { font-size: 3rem; background: linear-gradient(135deg, #667eea, #764ba2); -webkit-background-clip: text; background-clip: text; color: transparent; margin-bottom: 10px; }
        .subtitle { opacity: 0.9; font-size: 1.3rem; margin-bottom: 15px; }
        .chat-area { background: rgba(0, 0, 0, 0.35); border-radius: 15px; padding: 20px; margin-bottom: 25px; height: 520px; overflow-y: auto; border: 1px solid rgba(255,255,255,0.08); }
        .message { margin-bottom: 18px; padding: 16px; border-radius: 16px; max-width: 85%; animation: fadeIn 0.4s ease; }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: translateY(0); } }
        .user-message { background: linear-gradient(135deg, #667eea, #764ba2); margin-left: auto; border-bottom-right-radius: 6px; }
        .ai-message { background: rgba(255, 255, 255, 0.09); border: 1px solid rgba(255, 255, 255, 0.15); border-bottom-left-radius: 6px; }
        .input-area { display: flex; gap: 12px; }
        #messageInput { flex: 1; padding: 16px 24px; border: 2px solid rgba(255, 255, 255, 0.18); border-radius: 50px; background: rgba(255, 255, 255, 0.08); color: white; font-size: 1.1rem; outline: none; transition: border-color 0.3s; }
        #messageInput:focus { border-color: #667eea; }
        .send-button { padding: 16px 36px; background: linear-gradient(135deg, #667eea, #764ba2); border: none; border-radius: 50px; color: white; font-size: 1.1rem; font-weight: bold; cursor: pointer; transition: all 0.25s; }
        .send-button:hover { transform: scale(1.06); box-shadow: 0 0 20px rgba(102, 126, 234, 0.4); }
        .quick-actions { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 25px; }
        .quick-button { padding: 12px 22px; background: rgba(255, 255, 255, 0.09); border: 1px solid rgba(255, 255, 255, 0.18); border-radius: 12px; color: white; cursor: pointer; transition: all 0.25s; font-size: 0.98rem; }
        .quick-button:hover { background: rgba(102, 126, 234, 0.25); border-color: #667eea; transform: translateY(-2px); }
        .status-bar { display: flex; justify-content: space-between; align-items: center; padding: 14px 18px; background: rgba(0, 0, 0, 0.35); border-radius: 12px; margin-bottom: 25px; font-size: 0.95rem; }
        .status-dot { width: 12px; height: 12px; border-radius: 50%; background: #4CAF50; animation: pulse 2.2s infinite; }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.45; } }
        .error-message { background: rgba(255, 80, 80, 0.25); border: 1px solid rgba(255, 80, 80, 0.5); color: #ff9999; padding: 14px; border-radius: 10px; margin: 12px 0; display: none; }
        .loading { opacity: 0.75; font-style: italic; color: #aaa; }
        
        /* News item styles */
        .news-response { margin: 10px 0; }
        .ai-intro { margin-bottom: 20px; padding-bottom: 10px; border-bottom: 1px solid rgba(255,255,255,0.1); }
        .news-container { display: flex; flex-direction: column; gap: 15px; }
        .news-item { background: rgba(255, 255, 255, 0.05); border-radius: 10px; padding: 15px; border-left: 3px solid #667eea; }
        .news-header { display: flex; justify-content: space-between; margin-bottom: 8px; font-size: 0.85em; color: #aaa; }
        .news-source { font-weight: bold; color: #667eea; }
        .news-date { color: #888; }
        .news-item h4 { margin-bottom: 10px; font-size: 1.1em; }
        .news-item p { color: #ccc; font-size: 0.95em; line-height: 1.5; margin-bottom: 10px; }
        .news-footer { margin-top: 10px; }
        .news-stats { margin-top: 15px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.1); font-size: 0.85em; color: #888; text-align: center; }
        
        /* Error and success states */
        .error { color: #ff6b6b; padding: 10px; background: rgba(255,0,0,0.1); border-radius: 8px; margin: 10px 0; }
        .success { color: #4CAF50; }
    </style>
</head>
<body>

    <!-- Login Screen -->
    <div id="loginScreen">
        <div class="login-box">
            <h1 class="login-title">Daybringer News</h1>
            <p class="login-subtitle">Please enter the access code</p>
            
            <input type="password" id="passwordInput" class="login-input" placeholder="Access code" autofocus>
            <button class="login-button" onclick="checkPassword()">Enter</button>
            
            <div id="loginError"></div>
        </div>
    </div>

    <!-- Punishment Screen (hidden until 4 fails) -->
    <div id="punishmentScreen">
        <video id="punishmentVideo" width="100%" height="100%" autoplay muted style="object-fit: cover; position: absolute; top: 0; left: 0; z-index: -1;">
            <source src="/static/punishment.mp4" type="video/mp4">
            Your browser does not support the video tag.
        </video>
        <div style="position: relative; z-index: 1;">
            <div style="font-size: 3rem; font-weight: bold; color: #ff4444;">YOU HAD YOUR CHANCE...</div>
            <div style="font-size: 1.5rem; margin-top: 40px; opacity: 0.8;">
                Enjoy your well-deserved timeout
            </div>
        </div>
    </div>

    <!-- Main Content (hidden until login) -->
    <div class="container" id="mainContent">
        <!-- Big Music Button -->
        <div style="display:flex; justify-content:center; margin-bottom:18px;">
            <button id="playMusicButton" class="quick-button" style="padding:18px 28px; font-size:1.05rem; background: linear-gradient(135deg,#ff8a00,#e52e71); border:none; color:#fff; border-radius:12px; box-shadow:0 6px 20px rgba(229,46,113,0.18);" onclick="openMusicPlayer()">▶️ Play Music</button>
        </div>
        <div class="header">
            <h1 class="title">🌅 Daybringer News</h1>
            <p class="subtitle">Your morning news companion</p>
        </div>
        
        <div class="status-bar">
            <div style="display: flex; align-items: center; gap: 12px;">
                <div class="status-dot"></div>
                <span>Status: <strong id="statusText">Checking...</strong></span>
            </div>
            <div id="serviceInfo">News Service: Checking...</div>
        </div>
        
        <div class="chat-area" id="chatMessages">
            <div class="message ai-message">
                <strong>🌅 Welcome to Daybringer News!</strong><br><br>
                I'm your dedicated news assistant.<br><br>
                Just type anything containing:<br>
                • <strong>news</strong><br>
                • <strong>headlines</strong><br>
                • <strong>latest</strong><br><br>
                Examples: "news", "tech news", "latest headlines", "what's the news today"<br><br>
                <em>Try one now ↓</em>
            </div>
        </div>
        
        <div id="errorMessage" class="error-message"></div>
        
        <div class="input-area">
            <input type="text" id="messageInput" placeholder="Type 'news', 'headlines', 'tech news'..." onkeypress="handleKeyPress(event)">
            <button class="send-button" id="sendButton" onclick="sendMessage()">Send</button>
        </div>

        <!-- Voice Selection Tab -->
        <div style="display: flex; gap: 8px; margin-bottom: 20px; padding: 15px; background: rgba(255, 255, 255, 0.05); border-radius: 12px; align-items: center; flex-wrap: wrap;">
            <span style="font-weight: bold; margin-right: 5px;">🎙️ Voice:</span>
            <button class="quick-button voice-select-btn" id="femaleVoice1" onclick="selectVoice('female', 0)" style="background: rgba(102, 126, 234, 0.4); border-color: #667eea;">♀️ Female 1</button>
            <button class="quick-button voice-select-btn" id="femaleVoice2" onclick="selectVoice('female', 1)" style="background: rgba(255, 255, 255, 0.1);">♀️ Female 2</button>
            <button class="quick-button voice-select-btn" id="maleVoice1" onclick="selectVoice('male', 0)" style="background: rgba(255, 255, 255, 0.1);">♂️ Male 1</button>
            <button class="quick-button voice-select-btn" id="maleVoice2" onclick="selectVoice('male', 1)" style="background: rgba(255, 255, 255, 0.1);">♂️ Male 2</button>
        </div>
        
        <div class="quick-actions">
            <button class="quick-button read-aloud-btn" id="readAloudButton" onclick="toggleReadAloud()" style="background: linear-gradient(135deg, #ff6b6b, #ff8e72); border-color: #ff6b6b; flex-grow: 1; font-weight: bold; font-size: 1.1rem;">🔊 READ ALOUD</button>
            <button class="quick-button" onclick="sendQuickCommand('weather')">🌍 Weather</button>
            <button class="quick-button" onclick="sendQuickCommand('tech news')">💻 Tech News</button>
            <button class="quick-button" onclick="sendQuickCommand('business news')">📈 Business News</button>
            <button class="quick-button" onclick="sendQuickCommand('sports news')">⚽ Sports News</button>
            <button class="quick-button" onclick="sendQuickCommand('gaming news')">🎮 Gaming News</button>
        </div>
    </div>

    <script>
        const CORRECT_PASSWORD = "666";
        let failedAttempts = 0;
        let punishmentInterval = null;
        
        // ====== COOLDOWN SYSTEM ======
        let lastRequestTime = 0;
        const COOLDOWN_SECONDS = 10;
        let cooldownInterval = null;
        
        function updateCooldownUI() {
            const currentTime = Date.now();
            const timeSinceLastRequest = (currentTime - lastRequestTime) / 1000;
            const remaining = COOLDOWN_SECONDS - timeSinceLastRequest;
            
            const sendBtn = document.getElementById('sendButton');
            
            if (remaining > 0) {
                sendBtn.disabled = true;
                sendBtn.style.opacity = '0.5';
                sendBtn.style.cursor = 'not-allowed';
                sendBtn.textContent = `Send (${Math.ceil(remaining)}s)`;
            } else {
                sendBtn.disabled = false;
                sendBtn.style.opacity = '1';
                sendBtn.style.cursor = 'pointer';
                sendBtn.textContent = 'Send';
                
                if (cooldownInterval) {
                    clearInterval(cooldownInterval);
                    cooldownInterval = null;
                }
            }
        }
        
        function startCooldown() {
            lastRequestTime = Date.now();
            updateCooldownUI();
            
            // Update every 100ms for smooth countdown
            if (cooldownInterval) clearInterval(cooldownInterval);
            cooldownInterval = setInterval(updateCooldownUI, 100);
        }

        function checkPassword() {
            const input = document.getElementById('passwordInput').value.trim();
            const errorEl = document.getElementById('loginError');
            
            if (input === CORRECT_PASSWORD) {
                document.getElementById('loginScreen').style.display = 'none';
                document.getElementById('mainContent').style.display = 'block';
                document.getElementById('messageInput').focus();
                // Check server status after login
                checkStatus();
                // Clear any punishment if it was active
                if (punishmentInterval) clearInterval(punishmentInterval);
            } else {
                failedAttempts++;
                errorEl.textContent = `Incorrect code. Attempts: ${failedAttempts}/4`;
                errorEl.style.color = "#ff9999";
                document.getElementById('passwordInput').value = "";
                document.getElementById('passwordInput').focus();

                if (failedAttempts >= 4) {
                    triggerPunishment();
                }
            }
        }

        function triggerPunishment() {
            // Hide login screen
            document.getElementById('loginScreen').style.display = 'none';
            
            // Show punishment screen with looping video
            const punishmentScreen = document.getElementById('punishmentScreen');
            punishmentScreen.style.display = 'flex';
            
            // Get video and track loop count
            const video = document.getElementById('punishmentVideo');
            let loopCount = 0;
            
            video.addEventListener('ended', function() {
                loopCount++;
                if (loopCount >= 4) {
                    // Stop after 4 loops
                    video.pause();
                } else {
                    // Play again
                    video.currentTime = 0;
                    video.play();
                }
            }, false);
            
            // Start playing
            video.play().catch(err => console.log('Video autoplay prevented:', err));
        }

        // Allow Enter key to submit password
        document.getElementById('passwordInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                checkPassword();
            }
        });

        // ====== TEXT-TO-SPEECH FUNCTIONALITY ======
        let isReading = false;
        let selectedVoiceGender = 'female';
        let selectedVoiceIndex = 0;  // 0 or 1 for first or second voice
        let availableVoices = [];

        // Load available voices
        function loadVoices() {
            availableVoices = window.speechSynthesis.getVoices();
        }

        window.speechSynthesis.onvoiceschanged = loadVoices;
        loadVoices();

        function selectVoice(gender, index) {
            selectedVoiceGender = gender;
            selectedVoiceIndex = index;
            
            // Update all button styles
            const buttons = ['femaleVoice1', 'femaleVoice2', 'maleVoice1', 'maleVoice2'];
            buttons.forEach(btnId => {
                const btn = document.getElementById(btnId);
                const isSelected = 
                    (btnId === 'femaleVoice1' && gender === 'female' && index === 0) ||
                    (btnId === 'femaleVoice2' && gender === 'female' && index === 1) ||
                    (btnId === 'maleVoice1' && gender === 'male' && index === 0) ||
                    (btnId === 'maleVoice2' && gender === 'male' && index === 1);
                
                btn.style.background = isSelected ? 'rgba(102, 126, 234, 0.4)' : 'rgba(255, 255, 255, 0.1)';
                btn.style.borderColor = isSelected ? '#667eea' : 'rgba(255,255,255,0.18)';
            });
        }

        function getSelectedVoice() {
            // Filter voices by gender
            let voiceList = availableVoices.filter(voice => {
                const name = voice.name.toLowerCase();
                if (selectedVoiceGender === 'female') {
                    return name.includes('female') || name.includes('woman') || name.includes('zira') || name.includes('victoria') || name.includes('samantha') || name.includes('karen');
                } else {
                    return name.includes('male') || name.includes('man') || name.includes('david') || name.includes('mark') || name.includes('george') || name.includes('tom');
                }
            });

            // If no specific gender voice found, use any available
            if (voiceList.length === 0) {
                voiceList = availableVoices;
            }

            // Return the selected index, or wrap around if not enough voices
            if (voiceList.length > selectedVoiceIndex) {
                return voiceList[selectedVoiceIndex];
            } else if (voiceList.length > 0) {
                return voiceList[0];
            }
            return null;
        }

        function toggleReadAloud() {
            if (isReading) {
                window.speechSynthesis.cancel();
                isReading = false;
                document.getElementById('readAloudButton').textContent = '🔊 READ ALOUD';
                document.getElementById('readAloudButton').style.opacity = '1';
            } else {
                readAllMessages();
            }
        }

        function readAllMessages() {
            const chatArea = document.getElementById('chatMessages');
            const messages = chatArea.querySelectorAll('.message');
            let allText = '';

            messages.forEach(msg => {
                // Extract text content, remove HTML tags
                let text = msg.textContent.trim();
                if (text) {
                    allText += text + '. ';
                }
            });

            if (!allText.trim()) {
                alert('No content to read. Fetch some news first!');
                return;
            }

            isReading = true;
            document.getElementById('readAloudButton').textContent = '⏸️ STOP';
            document.getElementById('readAloudButton').style.opacity = '0.7';

            const utterance = new SpeechSynthesisUtterance(allText);
            const selectedVoice = getSelectedVoice();
            if (selectedVoice) {
                utterance.voice = selectedVoice;
            }
            utterance.rate = 0.9;      // Slightly slower for clarity
            utterance.pitch = selectedVoiceGender === 'female' ? 1.2 : 0.8;  // Adjust pitch by gender
            utterance.volume = 1;

            utterance.onend = () => {
                isReading = false;
                document.getElementById('readAloudButton').textContent = '🔊 READ ALOUD';
                document.getElementById('readAloudButton').style.opacity = '1';
            };

            window.speechSynthesis.speak(utterance);
        }

            // Open music player in a new window
            function openMusicPlayer() {
                const w = 420;
                const h = 160;
                const left = (screen.width/2)-(w/2);
                const top = (screen.height/2)-(h/2);
                window.open('/music', 'Daybringer Music', `width=${w},height=${h},left=${left},top=${top}`);
            }

        // ====== MAIN FUNCTIONALITY ======
        
        async function checkStatus() {
            try {
                const response = await fetch('/api/status');
                if (!response.ok) {
                    throw new Error(`Server error: ${response.status}`);
                }
                
                const data = await response.json();
                console.log('Status response:', data);
                
                // Update status display
                const statusText = document.getElementById('statusText');
                const serviceInfo = document.getElementById('serviceInfo');
                
                if (data.connection === 'YES' || data.services?.news === 'AVAILABLE') {
                    statusText.textContent = 'Online';
                    statusText.style.color = '##ff0000';
                    serviceInfo.textContent = `News Service: Connected ✓`;
                } else {
                    statusText.textContent = 'Online';
                    statusText.style.color = '#ff0000';
                    serviceInfo.textContent = `News Service: Disconnected ✗`;
                }
                
            } catch (error) {
                console.error('Status check error:', error);
                document.getElementById('statusText').textContent = 'Online';
                document.getElementById('statusText').style.color = '#ff6b6b';
                document.getElementById('serviceInfo').textContent = 'Cannot connect to server';
                
                showError('Cannot connect to server. Make sure Flask is running: python daybringer_ultimate.py');
            }
        }
        
        async function sendMessage() {
            const input = document.getElementById('messageInput');
            const message = input.value.trim();
            const chat = document.getElementById('chatMessages');
            
            // Check cooldown
            const currentTime = Date.now();
            const timeSinceLastRequest = (currentTime - lastRequestTime) / 1000;
            if (timeSinceLastRequest < COOLDOWN_SECONDS) {
                showError(`Please wait ${Math.ceil(COOLDOWN_SECONDS - timeSinceLastRequest)} seconds before sending another message.`);
                return;
            }
            
            if (!message) return;
            
            hideError();
            
            // Start cooldown
            startCooldown();
            
            // Add user message
            const userMsg = document.createElement('div');
            userMsg.className = 'message user-message';
            userMsg.textContent = message;
            chat.appendChild(userMsg);
            
            input.value = '';
            chat.scrollTop = chat.scrollHeight;
            
            // Show loading
            const loading = document.createElement('div');
            loading.className = 'message ai-message loading';
            loading.innerHTML = '<em>Fetching news...</em>';
            chat.appendChild(loading);
            chat.scrollTop = chat.scrollHeight;
            
            try {
                console.log('Sending message:', message);
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 
                        'Content-Type': 'application/json' 
                    },
                    body: JSON.stringify({ message: message })
                });
                
                console.log('Response status:', response.status);
                
                const data = await response.json();
                console.log('Response data:', data);
                // start cooldown on successful send
                if (response.ok) startCooldown();
                
                // Remove loading
                chat.removeChild(loading);
                
                // Add AI response
                const aiMsg = document.createElement('div');
                aiMsg.className = 'message ai-message';
                
                if (data.success) {
                    aiMsg.innerHTML = data.html;
                } else {
                    aiMsg.innerHTML = data.html || `<strong>❌ Error:</strong> ${data.error || 'Unknown error'}`;
                }
                
                chat.appendChild(aiMsg);
                chat.scrollTop = chat.scrollHeight;
                
                // Update status if news was fetched
                if (data.news_data) {
                    const serviceInfo = document.getElementById('serviceInfo');
                    serviceInfo.textContent = `News Service: Connected (${data.news_data.articles_count || 0} articles)`;
                }
                
            } catch (error) {
                console.error('Send message error:', error);
                // Remove loading
                if (loading.parentNode === chat) {
                    chat.removeChild(loading);
                }
                
                showError(`Network error: ${error.message}`);
                
                // Add error message to chat
                const errorMsg = document.createElement('div');
                errorMsg.className = 'message ai-message';
                errorMsg.innerHTML = '❌ Could not connect to server. Is Flask running?';
                chat.appendChild(errorMsg);
                chat.scrollTop = chat.scrollHeight;
            }
        }
        
        function sendQuickCommand(command) {
            document.getElementById('messageInput').value = command;
            sendMessage();
        }
        
        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                event.preventDefault();
                sendMessage();
            }
        }
        
        function showError(msg) {
            const el = document.getElementById('errorMessage');
            el.textContent = msg;
            el.style.display = 'block';
            setTimeout(() => el.style.display = 'none', 6000);
        }
        
        function hideError() {
            document.getElementById('errorMessage').style.display = 'none';
        }
        
        // Auto-focus password input on page load
        document.addEventListener('DOMContentLoaded', () => {
            document.getElementById('passwordInput').focus();
        });
    </script>
</body>
</html>
