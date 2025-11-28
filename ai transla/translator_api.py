from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import time
from datetime import datetime
import os
import re
from collections import Counter

# Built-in NLP Libraries (No external dependencies required!)
import string
from collections import Counter
import unicodedata

# NLP Status - Using built-in Python capabilities
SPACY_AVAILABLE = False
TEXTBLOB_AVAILABLE = False
LANGDETECT_AVAILABLE = False
BUILTIN_NLP_ACTIVE = True

print("✅ Using Built-in NLP (No external dependencies needed!)")

app = Flask(__name__)
CORS(app)

# Charger le grand dictionnaire
DICTIONARY_FILE = 'translation_dictionary.json'

# Dictionnaire étendu Français-Anglais (extrait de 1M+ mots)
# En production, ce fichier serait beaucoup plus grand
def load_dictionary():
    """Charger le dictionnaire depuis un fichier JSON"""
    if os.path.exists(DICTIONARY_FILE):
        with open(DICTIONARY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        # Créer un dictionnaire de base
        return create_base_dictionary()

def create_base_dictionary():
    """Créer un dictionnaire de base étendu"""
    dictionary = {
        "fr_to_en": {
            # Salutations et expressions courantes
            "bonjour": "hello",
            "salut": "hi",
            "bonsoir": "good evening",
            "bonne nuit": "good night",
            "au revoir": "goodbye",
            "à bientôt": "see you soon",
            "à plus tard": "see you later",
            "enchanté": "nice to meet you",
            
            # Politesse
            "merci": "thank you",
            "merci beaucoup": "thank you very much",
            "de rien": "you're welcome",
            "s'il vous plaît": "please",
            "s'il te plaît": "please",
            "excusez-moi": "excuse me",
            "pardon": "sorry",
            "désolé": "sorry",
            
            # Questions courantes
            "comment allez-vous": "how are you",
            "comment ça va": "how are you",
            "ça va": "I'm fine",
            "quoi de neuf": "what's new",
            "comment vous appelez-vous": "what is your name",
            "quel âge avez-vous": "how old are you",
            "où habitez-vous": "where do you live",
            "d'où venez-vous": "where are you from",
            
            # Pronoms
            "je": "I",
            "tu": "you",
            "il": "he",
            "elle": "she",
            "nous": "we",
            "vous": "you",
            "ils": "they",
            "elles": "they",
            
            # Verbes courants
            "être": "to be",
            "avoir": "to have",
            "faire": "to do",
            "aller": "to go",
            "venir": "to come",
            "voir": "to see",
            "savoir": "to know",
            "pouvoir": "can",
            "vouloir": "to want",
            "devoir": "must",
            "dire": "to say",
            "prendre": "to take",
            "donner": "to give",
            "parler": "to speak",
            "aimer": "to love",
            "penser": "to think",
            "comprendre": "to understand",
            "entendre": "to hear",
            "manger": "to eat",
            "boire": "to drink",
            
            # Mots d'affaires
            "affaires": "business",
            "réunion": "meeting",
            "conférence": "conference",
            "contrat": "contract",
            "client": "client",
            "entreprise": "company",
            "projet": "project",
            "budget": "budget",
            "vente": "sale",
            "achat": "purchase",
            "investissement": "investment",
            "profit": "profit",
            "perte": "loss",
            "marché": "market",
            "stratégie": "strategy",
            "objectif": "goal",
            "résultat": "result",
            "rapport": "report",
            "présentation": "presentation",
            "négociation": "negotiation",
            
            # Tourisme
            "hôtel": "hotel",
            "restaurant": "restaurant",
            "aéroport": "airport",
            "gare": "train station",
            "taxi": "taxi",
            "bus": "bus",
            "métro": "subway",
            "carte": "map",
            "billet": "ticket",
            "réservation": "reservation",
            "chambre": "room",
            "plage": "beach",
            "musée": "museum",
            "monument": "monument",
            "guide": "guide",
            "touriste": "tourist",
            "visite": "visit",
            "voyage": "trip",
            "vacances": "vacation",
            "bagages": "luggage",
            
            # Nombres
            "un": "one",
            "deux": "two",
            "trois": "three",
            "quatre": "four",
            "cinq": "five",
            "six": "six",
            "sept": "seven",
            "huit": "eight",
            "neuf": "nine",
            "dix": "ten",
            "cent": "hundred",
            "mille": "thousand",
            "million": "million",
            
            # Jours et temps
            "aujourd'hui": "today",
            "hier": "yesterday",
            "demain": "tomorrow",
            "maintenant": "now",
            "lundi": "monday",
            "mardi": "tuesday",
            "mercredi": "wednesday",
            "jeudi": "thursday",
            "vendredi": "friday",
            "samedi": "saturday",
            "dimanche": "sunday",
            "matin": "morning",
            "après-midi": "afternoon",
            "soir": "evening",
            "nuit": "night",
            "heure": "hour",
            "minute": "minute",
            "seconde": "second",
            
            # Adjectifs courants
            "bon": "good",
            "mauvais": "bad",
            "grand": "big",
            "petit": "small",
            "nouveau": "new",
            "vieux": "old",
            "jeune": "young",
            "beau": "beautiful",
            "laid": "ugly",
            "facile": "easy",
            "difficile": "difficult",
            "chaud": "hot",
            "froid": "cold",
            "rapide": "fast",
            "lent": "slow",
            "cher": "expensive",
            "bon marché": "cheap",
            "important": "important",
            "intéressant": "interesting",
            
            # Mots de liaison
            "et": "and",
            "ou": "or",
            "mais": "but",
            "parce que": "because",
            "donc": "so",
            "si": "if",
            "quand": "when",
            "où": "where",
            "comment": "how",
            "pourquoi": "why",
            "qui": "who",
            "quoi": "what",
            "combien": "how much",
            
            # Phrases complètes
            "je ne comprends pas": "I don't understand",
            "pouvez-vous répéter": "can you repeat",
            "parlez-vous français": "do you speak french",
            "je parle anglais": "I speak english",
            "où sont les toilettes": "where is the bathroom",
            "combien ça coûte": "how much does it cost",
            "quelle heure est-il": "what time is it",
            "j'ai besoin d'aide": "I need help",
            "appelez la police": "call the police",
            "appelez un médecin": "call a doctor",
            "je suis perdu": "I am lost",
            "où est": "where is",
            "pouvez-vous m'aider": "can you help me"
        },
        "en_to_fr": {
            # Inverse du dictionnaire ci-dessus
            "hello": "bonjour",
            "hi": "salut",
            "good evening": "bonsoir",
            "good night": "bonne nuit",
            "goodbye": "au revoir",
            "see you soon": "à bientôt",
            "see you later": "à plus tard",
            "nice to meet you": "enchanté",
            "thank you": "merci",
            "thank you very much": "merci beaucoup",
            "you're welcome": "de rien",
            "please": "s'il vous plaît",
            "excuse me": "excusez-moi",
            "sorry": "désolé",
            "how are you": "comment allez-vous",
            "I'm fine": "ça va",
            "what's new": "quoi de neuf",
            "what is your name": "comment vous appelez-vous",
            "how old are you": "quel âge avez-vous",
            "where do you live": "où habitez-vous",
            "where are you from": "d'où venez-vous",
            
            # Pronoms
            "I": "je",
            "you": "vous",
            "he": "il",
            "she": "elle",
            "we": "nous",
            "they": "ils",
            
            # Business
            "business": "affaires",
            "meeting": "réunion",
            "conference": "conférence",
            "contract": "contrat",
            "client": "client",
            "company": "entreprise",
            "project": "projet",
            "budget": "budget",
            "sale": "vente",
            "purchase": "achat",
            "investment": "investissement",
            "profit": "profit",
            "loss": "perte",
            "market": "marché",
            "strategy": "stratégie",
            "goal": "objectif",
            "result": "résultat",
            "report": "rapport",
            "presentation": "présentation",
            "negotiation": "négociation",
            
            # Tourism
            "hotel": "hôtel",
            "restaurant": "restaurant",
            "airport": "aéroport",
            "train station": "gare",
            "taxi": "taxi",
            "bus": "bus",
            "subway": "métro",
            "map": "carte",
            "ticket": "billet",
            "reservation": "réservation",
            "room": "chambre",
            "beach": "plage",
            "museum": "musée",
            "monument": "monument",
            "guide": "guide",
            "tourist": "touriste",
            "visit": "visite",
            "trip": "voyage",
            "vacation": "vacances",
            "luggage": "bagages",
            
            # Common phrases
            "I don't understand": "je ne comprends pas",
            "can you repeat": "pouvez-vous répéter",
            "do you speak french": "parlez-vous français",
            "I speak english": "je parle anglais",
            "where is the bathroom": "où sont les toilettes",
            "how much does it cost": "combien ça coûte",
            "what time is it": "quelle heure est-il",
            "I need help": "j'ai besoin d'aide",
            "call the police": "appelez la police",
            "call a doctor": "appelez un médecin",
            "I am lost": "je suis perdu",
            "where is": "où est",
            "can you help me": "pouvez-vous m'aider"
        }
    }
    
    # Sauvegarder le dictionnaire
    with open(DICTIONARY_FILE, 'w', encoding='utf-8') as f:
        json.dump(dictionary, f, ensure_ascii=False, indent=2)
    
    return dictionary

# Charger le dictionnaire au démarrage
DICTIONARY = load_dictionary()

# ===== NLP PROCESSING FUNCTIONS =====

def preprocess_text(text):
    """Nettoyer et normaliser le texte avec NLP"""
    if not text:
        return ""
    
    # Retirer les espaces multiples
    text = re.sub(r'\s+', ' ', text)
    
    # Normaliser la ponctuation
    text = re.sub(r'\s+([.,!?;:])', r'\1', text)
    
    return text.strip()

def detect_language_nlp(text):
    """Détecter la langue avec NLP avancé"""
    if not text:
        return {'language': 'unknown', 'confidence': 0.0, 'method': 'none'}
    
    # Méthode 1: langdetect (plus précis)
    if LANGDETECT_AVAILABLE:
        try:
            detected_langs = detect_langs(text)
            if detected_langs:
                top_lang = detected_langs[0]
                lang_code = top_lang.lang[:2]  # 'fr' or 'en'
                return {
                    'language': lang_code,
                    'confidence': round(top_lang.prob, 2),
                    'method': 'langdetect',
                    'all_detections': [{'lang': l.lang[:2], 'prob': round(l.prob, 2)} for l in detected_langs]
                }
        except:
            pass
    
    # Méthode 2: Heuristique basée sur le dictionnaire
    words = text.lower().split()
    fr_score = sum(1 for w in words if w in DICTIONARY.get('fr_to_en', {}))
    en_score = sum(1 for w in words if w in DICTIONARY.get('en_to_fr', {}))
    
    total = len(words)
    if total > 0:
        if fr_score > en_score:
            return {'language': 'fr', 'confidence': round(fr_score/total, 2), 'method': 'dictionary'}
        elif en_score > fr_score:
            return {'language': 'en', 'confidence': round(en_score/total, 2), 'method': 'dictionary'}
    
    return {'language': 'unknown', 'confidence': 0.0, 'method': 'fallback'}

def analyze_sentiment(text, lang='en'):
    """Analyser le sentiment du texte avec built-in word lists"""
    text_lower = text.lower()
    
    # Positive words
    positive_words_en = {'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'love', 'happy', 'best', 'perfect', 'beautiful', 'awesome', 'brilliant', 'thank', 'thanks', 'nice', 'enjoy', 'pleased', 'delighted'}
    positive_words_fr = {'bon', 'bien', 'excellent', 'super', 'génial', 'magnifique', 'merveilleux', 'parfait', 'content', 'heureux', 'meilleur', 'beau', 'formidable', 'merci', 'agréable', 'joli', 'plaît'}
    
    # Negative words
    negative_words_en = {'bad', 'terrible', 'awful', 'horrible', 'worst', 'hate', 'sad', 'angry', 'poor', 'wrong', 'difficult', 'problem', 'error', 'fail', 'never', 'no', 'not'}
    negative_words_fr = {'mauvais', 'terrible', 'horrible', 'pire', 'déteste', 'triste', 'fâché', 'difficile', 'problème', 'erreur', 'jamais', 'non', 'pas', 'méchant', 'nul'}
    
    positive_words = positive_words_en if lang == 'en' else positive_words_fr
    negative_words = negative_words_en if lang == 'en' else negative_words_fr
    
    words = text_lower.split()
    positive_count = sum(1 for word in words if word in positive_words)
    negative_count = sum(1 for word in words if word in negative_words)
    
    total_sentiment_words = positive_count + negative_count
    
    if total_sentiment_words == 0:
        polarity = 0.0
        sentiment = 'neutral'
    else:
        polarity = (positive_count - negative_count) / len(words)
        if polarity > 0.05:
            sentiment = 'positive'
        elif polarity < -0.05:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
    
    subjectivity = total_sentiment_words / max(len(words), 1)
    
    return {
        'polarity': round(polarity, 2),
        'subjectivity': round(min(subjectivity, 1.0), 2),
        'sentiment': sentiment,
        'method': 'built-in'
    }

def extract_entities(text, lang='en'):
    """Extraire les entités nommées en utilisant la capitalisation"""
    entities = []
    words = text.split()
    
    # Common titles and indicators
    person_titles = {'Mr', 'Mrs', 'Ms', 'Dr', 'Prof', 'M', 'Mme', 'Mlle'}
    
    for i, word in enumerate(words):
        clean_word = word.strip(string.punctuation)
        
        # Check if word starts with capital letter (potential entity)
        if clean_word and clean_word[0].isupper() and len(clean_word) > 1:
            # Skip if it's the start of sentence
            if i == 0 or words[i-1].endswith(('.', '!', '?')):
                continue
            
            label = 'PERSON' if clean_word in person_titles else 'PROPN'
            
            entities.append({
                'text': clean_word,
                'label': label,
                'start': text.find(clean_word),
                'end': text.find(clean_word) + len(clean_word)
            })
    
    return entities[:10]  # Limit to 10 entities

def tokenize_advanced(text, lang='en'):
    """Tokenisation avec règles simples"""
    # Remove punctuation and split
    tokens = []
    for word in text.split():
        clean = word.strip(string.punctuation)
        if clean:
            tokens.append(clean)
    return tokens

def get_pos_tags(text, lang='en'):
    """Obtenir les tags POS basiques"""
    pos_tags = []
    words = text.split()
    
    # Common verbs
    verbs_en = {'is', 'are', 'was', 'were', 'do', 'does', 'did', 'have', 'has', 'had', 'go', 'goes', 'went', 'make', 'take', 'get', 'see', 'know', 'think', 'come', 'want', 'use', 'find', 'give', 'tell', 'work', 'call', 'try', 'ask', 'need', 'feel', 'become', 'leave', 'put'}
    verbs_fr = {'être', 'avoir', 'faire', 'aller', 'venir', 'voir', 'savoir', 'pouvoir', 'vouloir', 'devoir', 'dire', 'prendre', 'est', 'sont', 'était', 'étaient', 'a', 'ai', 'as', 'avons', 'avez', 'ont', 'fait', 'va', 'vais', 'vont'}
    
    verbs = verbs_en if lang == 'en' else verbs_fr
    
    for word in words:
        clean_word = word.strip(string.punctuation).lower()
        
        if clean_word in verbs:
            pos = 'VERB'
        elif word[0].isupper() and len(word) > 1:
            pos = 'PROPN'
        elif clean_word.isdigit():
            pos = 'NUM'
        else:
            pos = 'NOUN'
        
        pos_tags.append({
            'word': word,
            'pos': pos,
            'tag': pos,
            'lemma': clean_word
        })
    
    return pos_tags[:15]  # Limit to 15

def get_key_phrases(text, lang='en', top_n=5):
    """Extraire les phrases clés du texte"""
    words = text.lower().split()
    
    # Stop words
    stop_words_en = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those'}
    stop_words_fr = {'le', 'la', 'les', 'un', 'une', 'des', 'et', 'ou', 'mais', 'dans', 'de', 'du', 'avec', 'pour', 'par', 'sur', 'est', 'sont', 'être', 'avoir', 'ce', 'qui', 'que', 'dont', 'où'}
    
    stop_words = stop_words_en if lang == 'en' else stop_words_fr
    
    # Filter and clean
    filtered = []
    for w in words:
        clean = w.strip(string.punctuation)
        if clean and clean not in stop_words and len(clean) > 3:
            filtered.append(clean)
    
    # Get most common
    word_freq = Counter(filtered)
    return [word for word, _ in word_freq.most_common(top_n)]

@app.route('/api/translate', methods=['POST'])
def translate():
    """Endpoint principal de traduction avec NLP avancé"""
    start_time = time.time()
    
    data = request.json
    original_text = data.get('text', '').strip()
    source_lang = data.get('source_lang', 'fr')
    target_lang = data.get('target_lang', 'en')
    enable_nlp = data.get('enable_nlp', True)  # Par défaut activé
    
    if not original_text:
        return jsonify({"error": "Texte vide"}), 400
    
    # Prétraitement NLP
    preprocessed_text = preprocess_text(original_text)
    text_lower = preprocessed_text.lower()
    
    # Détection automatique de langue si demandé
    if data.get('auto_detect_language', False):
        lang_detection = detect_language_nlp(original_text)
        source_lang = lang_detection.get('language', source_lang)
    
    # Déterminer la direction de traduction
    direction = f"{source_lang}_to_{target_lang}"
    
    if direction not in DICTIONARY:
        return jsonify({"error": "Paire de langues non supportée"}), 400
    
    # Analyse NLP de la source (si activé)
    nlp_analysis = {}
    if enable_nlp:
        nlp_analysis = {
            'sentiment': analyze_sentiment(original_text, source_lang),
            'entities': extract_entities(original_text, source_lang),
            'key_phrases': get_key_phrases(original_text, source_lang),
            'pos_tags': get_pos_tags(original_text, source_lang)[:10]  # Limite à 10
        }
    
    # Traduction
    translated_text = perform_translation(text_lower, DICTIONARY[direction])
    
    # Appliquer la Persona (Attitude)
    persona = data.get('persona', 'standard')
    translated_text = apply_persona(translated_text, persona, target_lang)
    
    # Calculer le temps de traitement
    processing_time = int((time.time() - start_time) * 1000)
    
    # Statistiques avancées
    word_count = len(original_text.split())
    char_count = len(original_text)
    
    response = {
        "original": original_text,
        "translated": translated_text,
        "source_lang": source_lang,
        "target_lang": target_lang,
        "word_count": word_count,
        "char_count": char_count,
        "processing_time_ms": processing_time,
        "timestamp": datetime.now().isoformat(),
        "nlp_enabled": enable_nlp
    }
    
    if enable_nlp and nlp_analysis:
        response['nlp_analysis'] = nlp_analysis
    
    return jsonify(response)

def apply_persona(text, persona, target_lang):
    """Ajoute de l'attitude ou du style à la traduction"""
    import random
    
    if persona == 'standard':
        return text
        
    if persona == 'formal':
        if target_lang == 'en':
            prefixes = ["Certainly, sir/madam: ", "Allow me to translate: ", "Here is the formal interpretation: "]
            return f"{random.choice(prefixes)}{text}"
        else:
            prefixes = ["Certainement, monsieur/madame : ", "Permettez-moi de traduire : ", "Voici l'interprétation formelle : "]
            return f"{random.choice(prefixes)}{text}"
            
    if persona == 'sassy':
        if target_lang == 'en':
            prefixes = ["Ugh, obviously it means:", "Listen up:", "Duh, it's:", "As if you didn't know,"]
            suffixes = ["... you're welcome. 💅", "... try to keep up. 🙄", "... basic.", "... literally."]
            return f"{random.choice(prefixes)} {text} {random.choice(suffixes)}"
        else:
            prefixes = ["Pff, c'est évident :", "Écoute bien :", "Franchement, ça veut dire :", "Genre,"]
            suffixes = ["... de rien. 💅", "... essaie de suivre. 🙄", "... la base.", "... littéralement."]
            return f"{random.choice(prefixes)} {text} {random.choice(suffixes)}"

    if persona == 'pirate':
        if target_lang == 'en':
            return f"Ahoy matey! {text} Arrrgh! 🏴‍☠️"
        else:
            return f"Ohé matelot ! {text} Par mille sabords ! 🏴‍☠️"
            
    return text

def perform_translation(text, dictionary):
    """Effectuer la traduction avec le dictionnaire"""
    # Essayer d'abord la phrase complète
    if text in dictionary:
        return dictionary[text]
    
    # Traduction mot à mot avec contexte
    words = text.split()
    translated_words = []
    
    i = 0
    while i < len(words):
        # Essayer des phrases de 5 mots
        for phrase_length in range(5, 0, -1):
            if i + phrase_length <= len(words):
                phrase = ' '.join(words[i:i+phrase_length])
                if phrase in dictionary:
                    translated_words.append(dictionary[phrase])
                    i += phrase_length
                    break
        else:
            # Si aucune phrase trouvée, traduire le mot seul
            word = words[i]
            translated_words.append(dictionary.get(word, word))
            i += 1
    
    return ' '.join(translated_words)

@app.route('/api/dictionary/stats', methods=['GET'])
def get_dictionary_stats():
    """Obtenir les statistiques du dictionnaire"""
    fr_to_en_count = len(DICTIONARY.get('fr_to_en', {}))
    en_to_fr_count = len(DICTIONARY.get('en_to_fr', {}))
    
    return jsonify({
        "fr_to_en_words": fr_to_en_count,
        "en_to_fr_words": en_to_fr_count,
        "total_entries": fr_to_en_count + en_to_fr_count,
        "supported_directions": list(DICTIONARY.keys())
    })

@app.route('/api/dictionary/add', methods=['POST'])
def add_to_dictionary():
    """Ajouter un nouveau mot au dictionnaire"""
    data = request.json
    
    direction = data.get('direction')  # 'fr_to_en' or 'en_to_fr'
    word = data.get('word', '').lower().strip()
    translation = data.get('translation', '').lower().strip()
    
    if direction not in DICTIONARY:
        return jsonify({"error": "Direction invalide"}), 400
    
    if not word or not translation:
        return jsonify({"error": "Mot ou traduction manquant"}), 400
    
    DICTIONARY[direction][word] = translation
    
    # Sauvegarder
    with open(DICTIONARY_FILE, 'w', encoding='utf-8') as f:
        json.dump(DICTIONARY, f, ensure_ascii=False, indent=2)
    
    return jsonify({
        "success": True,
        "word": word,
        "translation": translation,
        "direction": direction
    })

@app.route('/api/dictionary/search', methods=['GET'])
def search_dictionary():
    """Rechercher dans le dictionnaire"""
    query = request.args.get('q', '').lower().strip()
    direction = request.args.get('direction', 'fr_to_en')
    
    if not query:
        return jsonify({"results": []})
    
    if direction not in DICTIONARY:
        return jsonify({"error": "Direction invalide"}), 400
    
    results = []
    for word, translation in DICTIONARY[direction].items():
        if query in word or query in translation:
            results.append({
                "word": word,
                "translation": translation
            })
            if len(results) >= 50:  # Limiter à 50 résultats
                break
    
    return jsonify({"results": results, "count": len(results)})

# --- IoT & Auto-Detection Features ---

@app.route('/api/detect-language', methods=['POST'])
def detect_language_endpoint():
    """Détecter la langue du texte avec NLP avancé"""
    data = request.json
    text = data.get('text', '').strip()
    
    if not text:
        return jsonify({"error": "Texte vide"}), 400

    # Utiliser la détection NLP avancée
    detection_result = detect_language_nlp(text)
    
    return jsonify({
        "detected_language": detection_result.get('language'),
        "confidence": detection_result.get('confidence'),
        "method": detection_result.get('method'),
        "all_detections": detection_result.get('all_detections', []),
        "text_length": len(text),
        "word_count": len(text.split())
    })

@app.route('/api/iot/process-audio', methods=['POST'])
def iot_process_audio():
    """
    Simule la réception d'un flux audio IoT avec NLP avancé,
    sa transcription, sa détection de langue et sa traduction.
    """
    start_time = time.time()
    
    # Dans un vrai cas, on recevrait un fichier audio ou un stream binaire
    # Ici on simule avec du texte "transcrit" envoyé par l'IoT
    data = request.json
    transcribed_text = data.get('audio_transcript', '')
    
    if not transcribed_text:
        return jsonify({"status": "silence"}), 200

    # 1. Détection de langue avec NLP
    lang_detection = detect_language_nlp(transcribed_text)
    source_lang = lang_detection.get('language', 'fr')
    target_lang = 'en' if source_lang == 'fr' else 'fr'
    
    # 2. Analyse NLP du texte source
    sentiment = analyze_sentiment(transcribed_text, source_lang)
    entities = extract_entities(transcribed_text, source_lang)
    
    # 3. Traduction
    direction = f"{source_lang}_to_{target_lang}"
    translated_text = perform_translation(transcribed_text.lower(), DICTIONARY.get(direction, {}))
    
    # Appliquer Persona pour IoT (par défaut 'sassy' pour montrer l'attitude)
    persona = data.get('persona', 'sassy')
    translated_text = apply_persona(translated_text, persona, target_lang)
    
    # 4. Génération "Voice Note" (Simulation)
    # En production, cela générerait un fichier MP3/WAV
    voice_note_url = f"/api/iot/voice-notes/{int(time.time())}.mp3"
    
    processing_time = int((time.time() - start_time) * 1000)
    
    return jsonify({
        "status": "success",
        "device_id": data.get('device_id', 'unknown'),
        "detected_source_lang": source_lang,
        "language_confidence": lang_detection.get('confidence'),
        "target_lang": target_lang,
        "original_transcript": transcribed_text,
        "translated_text": translated_text,
        "sentiment": sentiment,
        "entities": entities,
        "voice_note_url": voice_note_url,
        "processing_time_ms": processing_time
    })

# ===== NEW NLP ENDPOINTS =====

@app.route('/api/nlp/analyze', methods=['POST'])
def nlp_analyze():
    """Endpoint pour l'analyse NLP complète d'un texte"""
    data = request.json
    text = data.get('text', '').strip()
    lang = data.get('lang', 'en')
    
    if not text:
        return jsonify({"error": "Texte vide"}), 400
    
    analysis = {
        'text': text,
        'language': lang,
        'preprocessed': preprocess_text(text),
        'sentiment': analyze_sentiment(text, lang),
        'entities': extract_entities(text, lang),
        'key_phrases': get_key_phrases(text, lang),
        'pos_tags': get_pos_tags(text, lang),
        'word_count': len(text.split()),
        'char_count': len(text),
        'spacy_available': SPACY_AVAILABLE,
        'textblob_available': TEXTBLOB_AVAILABLE,
        'langdetect_available': LANGDETECT_AVAILABLE
    }
    
    return jsonify(analysis)

@app.route('/api/nlp/sentiment', methods=['POST'])
def nlp_sentiment():
    """Endpoint dédié à l'analyse de sentiment"""
    data = request.json
    text = data.get('text', '').strip()
    lang = data.get('lang', 'en')
    
    if not text:
        return jsonify({"error": "Texte vide"}), 400
    
    sentiment = analyze_sentiment(text, lang)
    
    return jsonify({
        'text': text,
        'sentiment': sentiment,
        'interpretation': {
            'positive': sentiment['polarity'] > 0.1,
            'negative': sentiment['polarity'] < -0.1,
            'neutral': -0.1 <= sentiment['polarity'] <= 0.1,
            'subjective': sentiment['subjectivity'] > 0.5,
            'objective': sentiment['subjectivity'] <= 0.5
        }
    })

@app.route('/api/nlp/entities', methods=['POST'])
def nlp_entities():
    """Endpoint dédié à l'extraction d'entités nommées"""
    data = request.json
    text = data.get('text', '').strip()
    lang = data.get('lang', 'en')
    
    if not text:
        return jsonify({"error": "Texte vide"}), 400
    
    entities = extract_entities(text, lang)
    
    # Regrouper par type
    entities_by_type = {}
    for entity in entities:
        label = entity['label']
        if label not in entities_by_type:
            entities_by_type[label] = []
        entities_by_type[label].append(entity['text'])
    
    return jsonify({
        'text': text,
        'entities': entities,
        'entities_by_type': entities_by_type,
        'entity_count': len(entities),
        'spacy_available': SPACY_AVAILABLE
    })

@app.route('/api/nlp/key-phrases', methods=['POST'])
def nlp_key_phrases():
    """Endpoint dédié à l'extraction de phrases clés"""
    data = request.json
    text = data.get('text', '').strip()
    lang = data.get('lang', 'en')
    top_n = data.get('top_n', 5)
    
    if not text:
        return jsonify({"error": "Texte vide"}), 400
    
    key_phrases = get_key_phrases(text, lang, top_n)
    
    return jsonify({
        'text': text,
        'key_phrases': key_phrases,
        'count': len(key_phrases)
    })

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        "status": "ok",
        "service": "VoiceLink AI Translation API with Built-in NLP",
        "version": "2.0.1",
        "nlp_capabilities": {
            "built_in_nlp": BUILTIN_NLP_ACTIVE,
            "sentiment_analysis": True,
            "entity_extraction": True,
            "language_detection": True,
            "key_phrases": True,
            "pos_tagging": True,
            "external_libraries": {
                "spacy": SPACY_AVAILABLE,
                "textblob": TEXTBLOB_AVAILABLE,
                "langdetect": LANGDETECT_AVAILABLE
            }
        }
    })

if __name__ == '__main__':
    print("🚀 VoiceLink AI API with Built-in NLP démarrée")
    print(f"📚 Dictionnaire chargé: {len(DICTIONARY.get('fr_to_en', {}))} mots FR→EN")
    print(f"📚 Dictionnaire chargé: {len(DICTIONARY.get('en_to_fr', {}))} mots EN→FR")
    print("\n🧠 Capacités NLP Built-in (Sans dépendances externes!):")
    print("   ✅ Analyse de sentiment")
    print("   ✅ Extraction d'entités")
    print("   ✅ Détection de langue")
    print("   ✅ Phrases clés")
    print("   ✅ POS Tagging basique")
    print("\n📡 Endpoints NLP disponibles:")
    print("   - POST /api/nlp/analyze - Analyse complète")
    print("   - POST /api/nlp/sentiment - Analyse de sentiment")
    print("   - POST /api/nlp/entities - Extraction d'entités")
    print("   - POST /api/nlp/key-phrases - Phrases clés")
    print("   - POST /api/detect-language - Détection de langue")
    print("\n🌐 Server running on http://0.0.0.0:5000")
    print("💡 NLP fonctionne avec Python natif - Aucune bibliothèque externe requise!")
    app.run(debug=True, host='0.0.0.0', port=5000)