"""
Multilingual NLP Preprocessing Pipeline for VibeVerse AI.
Provides Unicode normalization, Devanagari and Romanized Hindi handling,
bilingual tokenization, and mood-to-theme mapping.
"""

import re
import unicodedata
from typing import List, Set

# Curated Bilingual Stopwords (English + Hindi Devanagari + Hindi Romanized)
ENGLISH_STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are",
    "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but",
    "by", "can", "did", "do", "does", "doing", "don", "down", "during", "each", "few", "for",
    "from", "further", "had", "has", "have", "having", "he", "her", "here", "hers", "herself",
    "him", "himself", "his", "how", "if", "in", "into", "is", "it", "its", "itself", "just",
    "me", "more", "most", "my", "myself", "no", "nor", "not", "now", "of", "off", "on", "once",
    "only", "or", "other", "our", "ours", "ourselves", "out", "over", "own", "same", "she",
    "should", "so", "some", "such", "than", "that", "the", "their", "theirs", "them",
    "themselves", "then", "there", "these", "they", "this", "those", "through", "to", "too",
    "under", "until", "up", "very", "was", "we", "were", "what", "when", "where", "which",
    "while", "who", "whom", "why", "with", "would", "you", "your", "yours", "yourself"
}

HINDI_DEVANAGARI_STOPWORDS = {
    "का", "के", "की", "को", "में", "से", "पर", "और", "है", "हैं", "था", "थी", "थे", "हो",
    "होता", "होती", "होते", "हुआ", "हुई", "हुए", "कर", "करता", "करती", "करते", "किया", "किए",
    "ने", "भी", "तो", "या", "इस", "उस", "यह", "वह", "जो", "जिस", "कि", "तक", "लिए", "अपने",
    "अपनी", "अपना", "सब", "कुछ", "एक", "दो", "गया", "गई", "गए", "रहा", "रही", "रहे"
}

HINDI_ROMANIZED_STOPWORDS = {
    "ka", "ke", "ki", "ko", "mein", "me", "se", "par", "aur", "hai", "hain", "tha", "thi", "the",
    "ho", "hota", "hoti", "hua", "hui", "hue", "kar", "karta", "karti", "kiya", "kiye", "ne",
    "bhi", "to", "ya", "is", "us", "yeh", "woh", "jo", "jis", "ki", "tak", "liye", "apne", "apni",
    "apna", "sab", "kuch", "ek", "gaya", "gayi", "raha", "rahi", "rahe"
}

ALL_BILINGUAL_STOPWORDS: Set[str] = ENGLISH_STOPWORDS | HINDI_DEVANAGARI_STOPWORDS | HINDI_ROMANIZED_STOPWORDS


def normalize_multilingual_text(text: str) -> str:
    """Normalize text using Unicode NFKC, preserving Devanagari and Latin scripts."""
    if not text:
        return ""
    # Unicode canonical composition
    normalized = unicodedata.normalize("NFKC", text)
    # Lowercase Latin while leaving Devanagari unchanged
    normalized = normalized.lower()
    # Remove excessive punctuation while keeping alphanumeric and unicode letters
    cleaned = re.sub(r"[^\w\s]", " ", normalized, flags=re.UNICODE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def tokenize_bilingual(text: str, remove_stopwords: bool = True) -> List[str]:
    """Tokenize multilingual text, retaining Hindi Devanagari and Romanized tokens."""
    cleaned = normalize_multilingual_text(text)
    tokens = [t for t in cleaned.split() if len(t) > 1]
    if remove_stopwords:
        tokens = [t for t in tokens if t not in ALL_BILINGUAL_STOPWORDS]
    return tokens


def extract_mood_profile_from_audio(features: dict) -> List[str]:
    """Derive primary and secondary mood tags from audio characteristics (energy, valence, tempo)."""
    energy = features.get("energy", 0.5)
    valence = features.get("valence", 0.5)
    tempo = features.get("tempo", 100)
    acousticness = features.get("acousticness", 0.5)

    derived_moods = []

    # High valence + high energy
    if valence >= 0.6 and energy >= 0.6:
        derived_moods.append("Energetic")
        derived_moods.append("Hopeful")
    # Low valence + low energy
    elif valence < 0.4 and energy < 0.4:
        derived_moods.append("Melancholic")
        derived_moods.append("Peaceful")
    # Low valence + high energy
    elif valence < 0.45 and energy >= 0.6:
        derived_moods.append("Intense")
        derived_moods.append("Dark")
    # High valence + low energy
    elif valence >= 0.5 and energy < 0.5:
        derived_moods.append("Romantic")
        derived_moods.append("Dreamy")
    else:
        derived_moods.append("Nostalgic")

    if acousticness > 0.7:
        derived_moods.append("Peaceful")
    if tempo > 130 and "Energetic" not in derived_moods:
        derived_moods.append("Energetic")

    return list(dict.fromkeys(derived_moods))
