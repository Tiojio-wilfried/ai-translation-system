// Global Variables
let recognition;
let isListening = false;
let currentTranslation = '';
let translationHistory = [];
let startTime;
let totalTranslations = 0;
let totalWords = 0;
let translationTimes = [];

// AI System State
let aiState = 'IDLE'; // IDLE, GREETING, LANG_SELECT, WAITING_START, TRANSLATING
let aiTargetLang = 'en-US'; // Default

// Initialize Speech Recognition
if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    recognition.continuous = true; // Enable continuous listening for real-time conversation
    recognition.interimResults = true; // Show interim results
    
    recognition.onstart = function() {
        updateAIVisuals('listening');
    };

    recognition.onresult = function(event) {
        const results = event.results;
        const lastResult = results[results.length - 1];
        const transcript = lastResult[0].transcript;
        const isFinal = lastResult.isFinal;
        
        console.log("Heard:", transcript, "Final:", isFinal);
        
        // Show interim results in real-time
        if (!isFinal && aiState === 'TRANSLATING') {
            document.getElementById('originalText').textContent = transcript + ' ...';
            document.getElementById('originalText').style.opacity = '0.6';
            return;
        }
        
        // Process final results
        document.getElementById('originalText').style.opacity = '1';
        
        if (aiState === 'TRANSLATING') {
            // Translation Mode
            document.getElementById('originalText').textContent = transcript;
            translateText(transcript);
        } else {
            // Command Mode
            processVoiceCommand(transcript);
        }
    };

    recognition.onerror = function(event) {
        console.error('Erreur de reconnaissance:', event.error);
        updateAIVisuals('error');
        // Auto-restart if in translation mode and not a fatal error
        if (aiState === 'TRANSLATING' && event.error !== 'not-allowed') {
            setTimeout(() => {
                try { recognition.start(); } catch(e){}
            }, 1000);
        }
    };

    recognition.onend = function() {
        console.log('Recognition ended, state:', aiState, 'speaking:', window.speechSynthesis.speaking);
        updateAIVisuals('idle');
        // Auto-restart listening if not speaking
        if (!window.speechSynthesis.speaking) {
            setTimeout(() => {
                if ((aiState !== 'IDLE' && aiState !== 'GREETING') && !window.speechSynthesis.speaking) {
                    try { 
                        recognition.start(); 
                        console.log('Recognition restarted automatically');
                    } catch(e){
                        console.error('Failed to restart:', e);
                    }
                }
            }, 500);
        }
    };
} else {
    alert('Votre navigateur ne supporte pas la reconnaissance vocale. Veuillez utiliser Chrome ou Edge.');
}

// --- Voice AI Logic ---

function initVoiceAI() {
    console.log('initVoiceAI called');
    
    // Check if recognition is available
    if (!recognition) {
        alert('❌ Speech Recognition is not supported in this browser. Please use Chrome or Edge.');
        console.error('Recognition not available');
        return;
    }
    
    document.getElementById('initAiBtn').style.display = 'none';
    document.getElementById('aiStatusText').textContent = "Initializing...";
    console.log('AI initialized, starting greeting...');
    
    // Start the flow
    setTimeout(() => {
        aiState = 'GREETING';
        console.log('State changed to GREETING');
        speakAI("Hello! I am Voice Link AI. How are you today?");
    }, 1000);
}

function speakAI(text) {
    console.log('speakAI called:', text);
    
    // Stop any ongoing recognition while speaking
    try { recognition.stop(); } catch(e){}
    
    updateAIVisuals('speaking');
    document.getElementById('aiStatusText').textContent = text;
    
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'en-US';
    utterance.rate = 1.0;
    
    utterance.onend = function() {
        console.log('Speech ended, starting recognition...');
        updateAIVisuals('listening');
        // After AI speaks, start listening for user response
        setTimeout(() => {
            try { 
                recognition.start(); 
                console.log('Recognition started successfully');
            } catch(e){
                console.error('Recognition start failed:', e);
            }
        }, 300); // Small delay to prevent overlap
    };
    
    utterance.onerror = function(e) {
        console.error('Speech synthesis error:', e);
        // Try to restart recognition even on error
        setTimeout(() => {
            try { recognition.start(); } catch(e){}
        }, 500);
    };
    
    window.speechSynthesis.speak(utterance);
    console.log('Speech synthesis started');
}

function processVoiceCommand(text) {
    const lowerText = text.toLowerCase();
    
    if (aiState === 'GREETING') {
        // User answered "How are you"
        aiState = 'LANG_SELECT';
        speakAI("That's good to hear. Which language would you like to translate to? French or English?");
    } 
    else if (aiState === 'LANG_SELECT') {
        if (lowerText.includes('french') || lowerText.includes('fran�ais')) {
            aiTargetLang = 'fr-FR';
            document.getElementById('targetLang').value = 'fr-FR';
            document.getElementById('sourceLang').value = 'en-US'; // Assume source is English
            aiState = 'WAITING_START';
            speakAI("French selected. Say 'Start translation' when you are ready.");
        } else if (lowerText.includes('english') || lowerText.includes('anglais')) {
            aiTargetLang = 'en-US';
            document.getElementById('targetLang').value = 'en-US';
            document.getElementById('sourceLang').value = 'fr-FR'; // Assume source is French
            aiState = 'WAITING_START';
            speakAI("English selected. Say 'Start translation' when you are ready.");
        } else {
            speakAI("I didn't catch that. Please say French or English.");
        }
    }
    else if (aiState === 'WAITING_START') {
        if (lowerText.includes('start') || lowerText.includes('commencer')) {
            aiState = 'TRANSLATING';
            // Hide overlay to show the interface
            document.getElementById('aiOverlay').style.display = 'none';
            
            // Update UI
            updateStatus('Conversation Mode Active', true);
            startListening(); // This sets the flags for the translation loop
            
            // Initial prompt
            const prompt = aiTargetLang === 'fr-FR' ? "C'est parti. Je vous �coute." : "Let's go. I'm listening.";
            const utterance = new SpeechSynthesisUtterance(prompt);
            utterance.lang = aiTargetLang;
            window.speechSynthesis.speak(utterance);
        } else {
            speakAI("Say 'Start translation' to begin.");
        }
    }
}

function updateAIVisuals(state) {
    const circle = document.getElementById('aiCircle');
    const subStatus = document.getElementById('aiSubStatus');
    
    if (state === 'speaking') {
        circle.style.transform = 'scale(1.2)';
        circle.style.boxShadow = '0 0 80px #a0aec0';
        circle.style.background = 'linear-gradient(135deg, #f6ad55 0%, #ed8936 100%)'; // Orange for speaking
        subStatus.textContent = "AI is speaking...";
    } else if (state === 'listening') {
        circle.style.transform = 'scale(1.1)';
        circle.style.boxShadow = '0 0 60px #48bb78';
        circle.style.background = 'linear-gradient(135deg, #48bb78 0%, #38a169 100%)'; // Green for listening
        subStatus.textContent = "Listening...";
    } else {
        circle.style.transform = 'scale(1)';
        circle.style.boxShadow = '0 0 50px #667eea';
        circle.style.background = 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'; // Purple idle
        subStatus.textContent = "Processing...";
    }
}

// Start Listening (Modified for AI Mode)
function startListening() {
    if (!recognition) return;

    // If we are already in the AI flow, just ensure recognition is running
    if (aiState === 'TRANSLATING') {
        isListening = true;
        startTime = Date.now();
        recognition.lang = document.getElementById('sourceLang').value;
        recognition.continuous = true; // Keep listening
        try { 
            recognition.start(); 
            console.log('Translation mode: continuous listening started');
        } catch(e) {
            console.error('Start listening error:', e);
        }
        return;
    }
    
    // ... existing manual start logic ...
    const sourceLang = document.getElementById('sourceLang').value;
    recognition.lang = sourceLang;
    
    // Check Long Range Mode
    const isLongRange = document.getElementById('longRangeToggle').checked;
    
    if (isLongRange) {
        // ... existing long range logic ...
            updateStatus('?? Initialisation Longue Port�e...', true);
        document.getElementById('signalStrength').style.display = 'block';
        
        setTimeout(() => {
            isListening = true;
            recognition.start();
            startTime = Date.now();
            
            document.getElementById('startBtn').disabled = true;
            document.getElementById('stopBtn').disabled = false;
            
            updateStatus('?? �coute Haute Fr�quence...', true);
            document.getElementById('listeningWave').style.display = 'flex';
            document.getElementById('originalText').classList.add('listening');
            
            updateDuration();
        }, 1000);
    } else {
        document.getElementById('signalStrength').style.display = 'none';
        isListening = true;
        recognition.start();
        startTime = Date.now();
        
        document.getElementById('startBtn').disabled = true;
        document.getElementById('stopBtn').disabled = false;
        
        updateStatus('�coute en cours...', true);
        document.getElementById('listeningWave').style.display = 'flex';
        document.getElementById('originalText').classList.add('listening');
        
        updateDuration();
    }
}

// Stop Listening
function stopListening() {
    isListening = false;
    if (recognition) {
        recognition.stop();
    }
    
    document.getElementById('startBtn').disabled = false;
    document.getElementById('stopBtn').disabled = true;
}

// Translate Text (Simulated with real API structure)
async function translateText(text) {
    const startTranslation = Date.now();
    document.getElementById('translatedText').classList.add('translating');

    const sourceLang = document.getElementById('sourceLang').value.split('-')[0];
    const targetLang = document.getElementById('targetLang').value.split('-')[0];
    const persona = document.getElementById('personaSelect').value;

    try {
        // Call Python Backend
        const response = await fetch('http://localhost:5000/api/translate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                text: text,
                source_lang: sourceLang,
                target_lang: targetLang,
                persona: persona
            })
        });

        let translation;
        let latency;

        if (response.ok) {
            const data = await response.json();
            translation = data.translated;
            latency = data.processing_time_ms;
        } else {
            // Fallback to simulation if API fails
            console.warn('API unavailable, using simulation');
            translation = await simulateTranslation(text, sourceLang, targetLang);
            const endTranslation = Date.now();
            latency = endTranslation - startTranslation;
        }
        
        document.getElementById('translatedText').textContent = translation;
        document.getElementById('translatedText').classList.remove('translating');
        document.getElementById('latency').textContent = latency + 'ms';
        
        currentTranslation = translation;
        
        // Update stats
        updateStats(text, latency);
        
        // Add to history
        addToHistory(text, translation);

        // Automatically speak the translation (Conversation Mode)
        speakTranslation();
        
    } catch (error) {
        console.error('Erreur de traduction:', error);
        // Fallback to simulation on network error
        try {
            const translation = await simulateTranslation(text, sourceLang, targetLang);
            document.getElementById('translatedText').textContent = translation;
            document.getElementById('translatedText').classList.remove('translating');
            currentTranslation = translation;
            addToHistory(text, translation);
            
            // Automatically speak the translation (Fallback)
            speakTranslation();
        } catch (e) {
            document.getElementById('translatedText').textContent = 'Erreur de traduction';
            document.getElementById('translatedText').classList.remove('translating');
        }
    }
}

// Simulate Translation (Replace with real API call)
async function simulateTranslation(text, sourceLang, targetLang) {
    // Simuler un d�lai r�seau
    await new Promise(resolve => setTimeout(resolve, 100 + Math.random() * 200));
    
    // Dictionnaire de base (en production, utiliser l'API backend)
    const dictionary = {
        'fr': {
            'bonjour': 'hello',
            'merci': 'thank you',
            'au revoir': 'goodbye',
            'comment allez-vous': 'how are you',
            'oui': 'yes',
            'non': 'no',
            's\'il vous pla�t': 'please',
            'excusez-moi': 'excuse me',
            'je suis': 'I am',
            'bienvenue': 'welcome'
        },
        'en': {
            'hello': 'bonjour',
            'thank you': 'merci',
            'goodbye': 'au revoir',
            'how are you': 'comment allez-vous',
            'yes': 'oui',
            'no': 'non',
            'please': 's\'il vous pla�t',
            'excuse me': 'excusez-moi',
            'I am': 'je suis',
            'welcome': 'bienvenue'
        }
    };

    const textLower = text.toLowerCase();
    
    // Recherche dans le dictionnaire
    if (dictionary[sourceLang] && dictionary[sourceLang][textLower]) {
        return dictionary[sourceLang][textLower];
    }

    // Traduction mot � mot pour les phrases non reconnues
    const words = textLower.split(' ');
    const translated = words.map(word => {
        return dictionary[sourceLang]?.[word] || word;
    });

    return translated.join(' ');
}

// Speak Translation
function speakTranslation() {
    if (!currentTranslation) {
        // If nothing to speak, just restart listening
        if (aiState === 'TRANSLATING') {
            setTimeout(() => {
                try { recognition.start(); } catch(e){}
            }, 500);
        }
        return;
    }

    // Stop recognition while speaking
    try { recognition.stop(); } catch(e){}

    const utterance = new SpeechSynthesisUtterance(currentTranslation);
    const targetLang = document.getElementById('targetLang').value;
    const persona = document.getElementById('personaSelect').value;
    
    utterance.lang = targetLang;
    
    // Base settings from sliders
    let rate = parseFloat(document.getElementById('speedRange').value);
    let pitch = 1.0;
    
    // Adjust voice based on Persona
    if (persona === 'sassy') {
        rate *= 1.1; // Speak faster
        pitch = 1.2; // Higher pitch
    } else if (persona === 'formal') {
        rate *= 0.9; // Slower, more deliberate
        pitch = 0.9; // Deeper voice
    } else if (persona === 'pirate') {
        rate *= 0.8;
        pitch = 0.6; // Deep growl
    }

    utterance.rate = rate;
    utterance.pitch = pitch;
    utterance.volume = parseFloat(document.getElementById('volumeRange').value);

    utterance.onend = function() {
        console.log('Translation speech ended, resuming listening...');
        // Resume listening after speaking
        if (aiState === 'TRANSLATING') {
            setTimeout(() => {
                try { 
                    recognition.start(); 
                    console.log('Recognition restarted after translation');
                } catch(e){
                    console.error('Failed to restart after translation:', e);
                }
            }, 500);
        }
    };

    utterance.onerror = function(e) {
        console.error('Translation speech error:', e);
        // Restart even on error
        if (aiState === 'TRANSLATING') {
            setTimeout(() => {
                try { recognition.start(); } catch(e){}
            }, 500);
        }
    };

    console.log('Speaking translation:', currentTranslation);
    speechSynthesis.speak(utterance);
}

// Update Status
function updateStatus(text, active) {
    document.getElementById('statusText').textContent = text;
    const indicator = document.getElementById('statusIndicator');
    if (active) {
        indicator.classList.add('active');
    } else {
        indicator.classList.remove('active');
    }
}

// Update Duration
function updateDuration() {
    if (!isListening) return;
    
    const elapsed = Math.floor((Date.now() - startTime) / 1000);
    const minutes = Math.floor(elapsed / 60);
    const seconds = elapsed % 60;
    document.getElementById('duration').textContent = 
        ${minutes}:;
    
    setTimeout(updateDuration, 1000);
}

// Update Stats
function updateStats(text, latency) {
    totalTranslations++;
    const words = text.split(' ').length;
    totalWords += words;
    translationTimes.push(latency);

    document.getElementById('totalTranslations').textContent = totalTranslations;
    document.getElementById('totalWords').textContent = totalWords;
    document.getElementById('wordCount').textContent = words + ' mots';

    const avgLatency = translationTimes.reduce((a, b) => a + b, 0) / translationTimes.length;
    document.getElementById('avgSpeed').textContent = Math.round(avgLatency) + 'ms';
}

// Add to History
function addToHistory(original, translation) {
    const time = new Date().toLocaleTimeString('fr-FR');
    const historyItem = {
        time: time,
        original: original,
        translation: translation
    };

    translationHistory.unshift(historyItem);
    if (translationHistory.length > 10) {
        translationHistory.pop();
    }

    renderHistory();
}

// Render History
function renderHistory() {
    const container = document.getElementById('historyContainer');
    
    if (translationHistory.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #6c757d;">Aucune traduction pour le moment</p>';
        return;
    }

    container.innerHTML = translationHistory.map(item => 
        <div class="history-item">
            <div class="time">? </div>
            <div class="text">
                <div><strong>Original:</strong> </div>
                <div><strong>Traduction:</strong> </div>
            </div>
        </div>
    ).join('');
}

// Clear History
function clearHistory() {
    if (confirm('Voulez-vous effacer tout l\'historique?')) {
        translationHistory = [];
        renderHistory();
        totalTranslations = 0;
        totalWords = 0;
        translationTimes = [];
        document.getElementById('totalTranslations').textContent = '0';
        document.getElementById('totalWords').textContent = '0';
        document.getElementById('avgSpeed').textContent = '0ms';
        document.getElementById('originalText').textContent = 'Cliquez sur "D�marrer" pour commencer...';
        document.getElementById('translatedText').textContent = 'La traduction appara�tra ici...';
    }
}

// Speed Range Change
document.getElementById('speedRange').addEventListener('input', function() {
    document.getElementById('speedValue').textContent = this.value + 'x';
});

// Volume Range Change
document.getElementById('volumeRange').addEventListener('input', function() {
    document.getElementById('volumeValue').textContent = Math.round(this.value * 100) + '%';
});

// Language Swap
document.getElementById('sourceLang').addEventListener('change', function() {
    const targetSelect = document.getElementById('targetLang');
    if (this.value === 'fr-FR') {
        targetSelect.value = 'en-US';
    } else {
        targetSelect.value = 'fr-FR';
    }
});

// --- IoT & Auto-Detection Logic ---

let isIoTConnected = false;
let autoDetectEnabled = false;

document.getElementById('autoDetectToggle').addEventListener('change', function(e) {
    autoDetectEnabled = e.target.checked;
    logIoT(Auto-d�tection );
});

function toggleIoTConnection() {
    const btn = document.getElementById('connectIotBtn');
    const statusBadge = document.getElementById('iotStatusBadge');
    const simulateBtn = document.getElementById('simulateIotInputBtn');
    const autoDetectToggle = document.getElementById('autoDetectToggle');
    const logDiv = document.getElementById('iotLog');

    if (!isIoTConnected) {
        // Simulate connection process
        btn.disabled = true;
        btn.textContent = 'Connexion...';
        
        setTimeout(() => {
            isIoTConnected = true;
            btn.disabled = false;
            btn.textContent = '? D�connecter';
            btn.classList.remove('btn-primary');
            btn.classList.add('btn-danger');
            
            statusBadge.textContent = 'Connect�';
            statusBadge.style.background = '#48bb78';
            statusBadge.style.color = 'white';
            
            simulateBtn.disabled = false;
            autoDetectToggle.disabled = false;
            logDiv.style.display = 'block';
            
            logIoT('Appareil "SmartBuds Pro" connect�');
            logIoT('Canal audio s�curis� �tabli');
        }, 1500);
    } else {
        isIoTConnected = false;
        btn.textContent = '?? Connecter Appareil';
        btn.classList.remove('btn-danger');
        btn.classList.add('btn-primary');
        
        statusBadge.textContent = 'D�connect�';
        statusBadge.style.background = '#cbd5e0';
        statusBadge.style.color = '#4a5568';
        
        simulateBtn.disabled = true;
        autoDetectToggle.disabled = true;
        autoDetectToggle.checked = false;
        autoDetectEnabled = false;
        
        logIoT('Appareil d�connect�');
    }
}

function logIoT(message) {
    const logDiv = document.getElementById('iotLog');
    const time = new Date().toLocaleTimeString();
    const entry = document.createElement('div');
    entry.textContent = [] ;
    logDiv.insertBefore(entry, logDiv.firstChild);
}

async function simulateIoTInput() {
    if (!isIoTConnected) return;

    // Simulate random audio input (text phrases)
    const phrases = [
        "Bonjour comment allez-vous",
        "Hello how are you doing",
        "Je voudrais r�server une table",
        "Where is the nearest train station",
        "L'addition s'il vous pla�t",
        "I need a taxi immediately"
    ];
    
    const randomPhrase = phrases[Math.floor(Math.random() * phrases.length)];
    
    logIoT(?? Audio re�u: "");
    
    // Visual feedback
    document.getElementById('listeningWave').style.display = 'flex';
    
    try {
        // Call Backend IoT Endpoint
        const response = await fetch('http://localhost:5000/api/iot/process-audio', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                audio_transcript: randomPhrase,
                device_id: "BUDS_001"
            })
        });

        if (response.ok) {
            const data = await response.json();
            
            // Update UI with detected info
            logIoT(?? Langue d�tect�e: );
            logIoT(?? Traduction: "");
            logIoT(?? Voice Note g�n�r�e: );
            
            // Update main display
            document.getElementById('originalText').textContent = data.original_transcript;
            document.getElementById('translatedText').textContent = data.translated_text;
            
            // Update dropdowns if auto-detect is on
            if (autoDetectEnabled) {
                const sourceVal = data.detected_source_lang === 'fr' ? 'fr-FR' : 'en-US';
                const targetVal = data.target_lang === 'fr' ? 'fr-FR' : 'en-US';
                document.getElementById('sourceLang').value = sourceVal;
                document.getElementById('targetLang').value = targetVal;
            }
            
            // Speak it (Simulate playing the voice note)
            const utterance = new SpeechSynthesisUtterance(data.translated_text);
            utterance.lang = data.target_lang === 'fr' ? 'fr-FR' : 'en-US';
            speechSynthesis.speak(utterance);
            
            addToHistory(data.original_transcript, data.translated_text);
            
        } else {
            logIoT('Erreur de traitement backend');
        }
    } catch (error) {
        logIoT('Erreur de connexion IoT');
        console.error(error);
    } finally {
        setTimeout(() => {
            document.getElementById('listeningWave').style.display = 'none';
        }, 1000);
    }
}

// Skip to Translation Mode (Quick Start)
function skipToTranslation() {
    console.log('Skipping to translation mode');
    
    if (!recognition) {
        alert('❌ Speech Recognition is not supported in this browser. Please use Chrome or Edge.');
        return;
    }
    
    // Hide overlay
    document.getElementById('aiOverlay').style.display = 'none';
    
    // Set default languages
    document.getElementById('sourceLang').value = 'en-US';
    document.getElementById('targetLang').value = 'fr-FR';
    aiTargetLang = 'fr-FR';
    
    // Go directly to translation mode
    aiState = 'TRANSLATING';
    updateStatus('Translation Mode Active', true);
    
    // Start listening immediately
    setTimeout(() => {
        isListening = true;
        startTime = Date.now();
        recognition.lang = 'en-US';
        recognition.continuous = true;
        
        try {
            recognition.start();
            console.log('Translation mode started (skip)');
            
            // Visual feedback
            document.getElementById('listeningWave').style.display = 'flex';
            document.getElementById('originalText').classList.add('listening');
            updateDuration();
            
            // Welcome message
            const utterance = new SpeechSynthesisUtterance("Translation mode active. Start speaking!");
            utterance.lang = 'en-US';
            window.speechSynthesis.speak(utterance);
        } catch(e) {
            console.error('Failed to start:', e);
            alert('Failed to start microphone. Please check permissions.');
        }
    }, 300);
}
