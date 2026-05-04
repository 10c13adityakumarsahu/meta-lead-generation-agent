import re

def extract_signals(text: str) -> list:
    """
    Extract signals from text (bio + captions).
    Can be upgraded to use NLP/AI later.
    """
    text = text.lower()
    signals = []
    
    # Extract actual hashtags used in the text
    hashtags = re.findall(r'#\w+', text)
    for tag in hashtags:
        signals.append(f"Hashtag: {tag}")
    
    # Common startup/builder regions
    regions = ["india", "singapore", "uk", "us", "london", "new york", "bangalore", "sf", "san francisco"]
    for r in regions:
        # crude word boundary check
        if f" {r} " in f" {text} " or f" {r}," in text or f" {r}." in text:
            signals.append(f"Region: {r.title()}")

    # Intent signals based on ICP
    intents = ["hiring", "looking for", "building", "launching", "beta", "mvp", "need dev", "fast execution", "startup"]
    for i in intents:
        if i in text:
            signals.append(f"Intent: {i}")

    # Avoid signals
    avoids = ["student", "beginner", "aspiring", "creator"]
    for a in avoids:
        if a in text:
            signals.append(f"Negative: {a}")
            
    # Deduplicate
    return list(set(signals))
