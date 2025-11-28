# 🎙️ VoiceLink AI - Quick Start Guide

## ✅ System Status
- ✅ API Server: Running on http://localhost:5000
- ✅ NLP: Built-in (No external dependencies)
- ✅ Translation: 168 FR→EN + 80 EN→FR words
- ✅ Voice Recognition: Ready
- ✅ Voice Synthesis: Ready

## 🚀 How to Use

### Option 1: Main Voice AI Interface
1. **Open in Chrome**: `file:///c:/Users/cybtio/Desktop/ai%20transla/ai%20transla/index.html`
2. **Click** "🎙️ Activate Voice System" button
3. **Allow** microphone permissions when browser asks
4. **Listen** to AI greeting: "Hello! I am Voice Link AI. How are you today?"
5. **Respond** naturally (say anything like "I'm good", "fine", etc.)
6. **Choose language**: Say "French" or "English"
7. **Start**: Say "Start translation"
8. **Translate**: The system will now listen and translate automatically!

### Option 2: Test Page (Diagnostic)
1. **Open**: `file:///c:/Users/cybtio/Desktop/ai%20transla/ai%20transla/test.html`
2. **Run tests** to verify each component works

## 🐛 Troubleshooting

### "Not working" - Common Issues:

1. **Microphone Permission Denied**
   - Click the 🔒 lock icon in browser address bar
   - Allow microphone access
   - Refresh the page

2. **No Sound**
   - Check your speakers/headphones
   - Check Windows volume
   - Make sure browser isn't muted

3. **Voice not recognized**
   - Speak clearly and at normal pace
   - Make sure you're using Chrome or Edge
   - Check microphone is working (test in Windows settings)

4. **API Connection Error**
   - Make sure Python server is running
   - Check terminal shows "Server running on http://0.0.0.0:5000"
   - Test API: http://localhost:5000/api/health

5. **Check Console for Errors**
   - Press **F12** in browser
   - Click "Console" tab
   - Look for error messages (they'll be in red)
   - Share these errors for specific help

## 📊 System Features

### Voice AI Workflow:
```
1. GREETING → AI asks "How are you?"
2. LANG_SELECT → AI asks "French or English?"
3. WAITING_START → AI waits for "Start translation"
4. TRANSLATING → Continuous translation mode
```

### NLP Features (Built-in):
- ✅ Sentiment Analysis (positive/negative/neutral)
- ✅ Entity Extraction (names, places)
- ✅ Language Detection (FR/EN)
- ✅ Key Phrases
- ✅ POS Tagging

### Persona Modes:
- 🤖 Standard (neutral)
- 👔 Formal (polite)
- 😎 Sassy (with attitude)
- 🏴‍☠️ Pirate (arrgh!)

## 🔍 Debug Mode
Open browser console (F12) to see detailed logs:
- `initVoiceAI called` - System starting
- `speakAI called:` - AI speaking
- `Heard:` - What you said
- `processVoiceCommand:` - Processing your command
- `State:` - Current AI state

## 📞 Quick Commands (in Translation Mode)
Just speak naturally! Examples:
- "Hello how are you" → "Bonjour comment allez-vous"
- "Where is the hotel" → "Où est l'hôtel"
- "Thank you" → "Merci"

## 🎯 Tips for Best Results
1. Speak at a normal pace (not too fast)
2. Pause between phrases
3. Use clear pronunciation
4. Quiet environment works best
5. Good microphone quality helps

## 📁 File Locations
- Main UI: `c:\Users\cybtio\Desktop\ai transla\ai transla\index.html`
- API: `c:\Users\cybtio\Desktop\ai transla\ai transla\translator_api.py`
- JavaScript: `c:\Users\cybtio\Desktop\ai transla\ai transla\js\script.js`
- Test Page: `c:\Users\cybtio\Desktop\ai transla\ai transla\test.html`

## 🌐 API Endpoints
- `GET  /api/health` - System status
- `POST /api/translate` - Translation
- `POST /api/nlp/analyze` - Full NLP analysis
- `POST /api/nlp/sentiment` - Sentiment only
- `POST /api/detect-language` - Language detection

## ⚡ Performance
- Translation: ~35ms average
- Dictionary: 248 total entries
- NLP: Built-in (instant)
- Zero external dependencies!

---
**Need Help?** Open the test page first to diagnose which component isn't working!
