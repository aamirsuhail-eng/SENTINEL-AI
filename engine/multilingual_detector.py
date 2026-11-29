import re

PHRASE_MAP = {
    # -------------------------
    # Kanglish (Kannada in English)
    # -------------------------
    "nimma bank account block agutte": (
        "your bank account will be blocked", "Kannada"
    ),
    "otp share madi": ("share your otp", "Kannada"),
    "nimma otp heli": ("share your otp", "Kannada"),
    "link click madi": ("click the link", "Kannada"),
    "money transfer madi": ("transfer money", "Kannada"),
    "nimma kyc expire agide": ("your kyc has expired", "Kannada"),

    # -------------------------
    # Native Kannada script
    # -------------------------
    "ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಖಾತೆ ಬ್ಲಾಕ್ ಆಗುತ್ತದೆ": (
        "your bank account will be blocked", "Kannada"
    ),
    "ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಖಾತೆ ಬ್ಲಾಕ್ ಆಗಲಿದೆ": (
        "your bank account will be blocked", "Kannada"
    ),
    "ನಿಮ್ಮ ಖಾತೆ ಬ್ಲಾಕ್ ಆಗುತ್ತದೆ": (
        "your account will be blocked", "Kannada"
    ),
    "ನಿಮ್ಮ otp ತಿಳಿಸಿ": (
        "share your otp", "Kannada"
    ),
    "ನಿಮ್ಮ otp ಹಂಚಿಕೊಳ್ಳಿ": (
        "share your otp", "Kannada"
    ),
    "otp ಹೇಳಿ": (
        "share your otp", "Kannada"
    ),
    "ಲಿಂಕ್ ಕ್ಲಿಕ್ ಮಾಡಿ": (
        "click the link", "Kannada"
    ),
    "ಲಿಂಕ್ ಮೇಲೆ ಕ್ಲಿಕ್ ಮಾಡಿ": (
        "click the link", "Kannada"
    ),
    "ತಕ್ಷಣ ಹಣ ವರ್ಗಾಯಿಸಿ": (
        "transfer money immediately", "Kannada"
    ),
    "ಹಣ ವರ್ಗಾಯಿಸಿ": (
        "transfer money", "Kannada"
    ),
    "ನಿಮ್ಮ kyc ಅಪ್ಡೇಟ್ ಮಾಡಿ": (
        "update your kyc", "Kannada"
    ),
    "kyc ನವೀಕರಿಸಿ": (
        "update kyc", "Kannada"
    ),
    "ನಿಮ್ಮ kyc ಅವಧಿ ಮುಗಿದಿದೆ": (
        "your kyc has expired", "Kannada"
    ),

    # -------------------------
    # Hinglish (Hindi in English)
    # -------------------------
    "aapka bank account band ho jayega": (
        "your bank account will be blocked", "Hindi"
    ),
    "aapka bank account block ho jayega": (
        "your bank account will be blocked", "Hindi"
    ),
    "apna otp share karein": (
        "share your otp", "Hindi"
    ),
    "otp bataiye": (
        "share your otp", "Hindi"
    ),
    "link par click karein": (
        "click the link", "Hindi"
    ),
    "paise transfer karein": (
        "transfer money", "Hindi"
    ),
    "kyc update karein": (
        "update kyc", "Hindi"
    ),
    "aapka account block ho jayega": (
        "your account will be blocked", "Hindi"
    ),
    "turant paise bheje": (
        "send money immediately", "Hindi"
    ),
    "inaam jeeta hai": (
        "you have won a prize", "Hindi"
    ),
    "inaam mila hai": (
        "you received a prize", "Hindi"
    ),

    # -------------------------
    # Native Hindi (Devanagari)
    # -------------------------
    "आपका बैंक खाता ब्लॉक हो जाएगा": (
        "your bank account will be blocked", "Hindi"
    ),
    "आपका बैंक खाता बंद हो जाएगा": (
        "your bank account will be blocked", "Hindi"
    ),
    "आपका खाता ब्लॉक हो जाएगा": (
        "your account will be blocked", "Hindi"
    ),
    "आपका खाता बंद हो जाएगा": (
        "your account will be blocked", "Hindi"
    ),
    "अपना ओटीपी बताइए": (
        "share your otp", "Hindi"
    ),
    "अपना otp बताइए": (
        "share your otp", "Hindi"
    ),
    "ओटीपी साझा करें": (
        "share your otp", "Hindi"
    ),
    "otp साझा करें": (
        "share your otp", "Hindi"
    ),
    "ओटीपी भेजें": (
        "share your otp", "Hindi"
    ),
    "लिंक पर क्लिक करें": (
        "click the link", "Hindi"
    ),
    "इस लिंक पर क्लिक करें": (
        "click the link", "Hindi"
    ),
    "तुरंत पैसे भेजें": (
        "send money immediately", "Hindi"
    ),
    "तुरंत पैसे ट्रांसफर करें": (
        "transfer money immediately", "Hindi"
    ),
    "पैसे ट्रांसफर करें": (
        "transfer money", "Hindi"
    ),
    "अपना बैंक विवरण साझा करें": (
        "share your bank details", "Hindi"
    ),
    "अपना बैंक विवरण दें": (
        "share your bank details", "Hindi"
    ),
    "केवाईसी अपडेट करें": (
        "update kyc", "Hindi"
    ),
    "kyc अपडेट करें": (
        "update kyc", "Hindi"
    ),
    "आपने इनाम जीता है": (
        "you have won a prize", "Hindi"
    ),
    "आपको इनाम मिला है": (
        "you received a prize", "Hindi"
    ),
}


def normalize_multilingual_message(message):
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Message must be a non-empty string.")

    normalized = message.lower().strip()
    matched_phrases = []
    detected_languages = set()

    # Match longer phrases first to avoid partial matches.
    sorted_phrases = sorted(PHRASE_MAP, key=len, reverse=True)

    for phrase in sorted_phrases:
        if phrase in normalized:
            english_phrase, language = PHRASE_MAP[phrase]

            normalized = re.sub(
                re.escape(phrase),
                english_phrase,
                normalized,
                flags=re.IGNORECASE
            )

            matched_phrases.append({
                "original": phrase,
                "normalized": english_phrase,
                "language": language
            })

            detected_languages.add(language)

    if len(detected_languages) > 1:
        detected_language = "Mixed Hindi-Kannada"
    elif detected_languages:
        detected_language = next(iter(detected_languages))
    else:
        detected_language = "English or Unsupported Language"

    return {
        "original_message": message,
        "normalized_message": normalized,
        "detected_language": detected_language,
        "matched_phrases": matched_phrases,
        "translation_method": "Phrase-based normalization"
    }


def analyze_multilingual_message(message):
    from engine.detector import analyze_message

    language_result = normalize_multilingual_message(message)

    detection_result = analyze_message(
        language_result["normalized_message"]
    )

    return {
        **language_result,
        "detection_result": detection_result
    }
