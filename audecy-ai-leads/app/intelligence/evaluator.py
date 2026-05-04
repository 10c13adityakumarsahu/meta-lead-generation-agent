from app.intelligence.signals import extract_signals

class Evaluator:
    def __init__(self, icp_text: str):
        self.icp_text = icp_text.lower()
        
        # Build simple vocabulary from ICP
        ignore_words = {"and", "or", "the", "a", "of", "in", "to", "for", "with", "without", "need", "avoid"}
        self.icp_keywords = [w for w in self.icp_text.replace("\n", " ").split() if len(w) > 3 and w not in ignore_words]

    def score_lead(self, bio: str, captions: str) -> int:
        """
        Dynamic scoring based on ICP content and extracted signals.
        """
        score = 0
        text = (bio + " " + captions).lower()
        
        # Match words from ICP text (dynamic scoring)
        for kw in self.icp_keywords:
            if kw in text:
                score += 5
                
        # Use extracted signals
        signals = extract_signals(text)
        for s in signals:
            if "Negative:" in s:
                score -= 30
            elif "Intent:" in s:
                score += 20
            elif "Region:" in s:
                score += 10
                
        # Base multiplier if looks like a founder based on ICP text explicitly mentioning founder
        if "founder" in text or "ceo" in text:
            score += 20
            
        # Cap score between 0 and 100
        return min(max(score, 0), 100)
