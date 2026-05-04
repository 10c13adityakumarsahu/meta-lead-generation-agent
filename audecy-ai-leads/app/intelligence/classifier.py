class Classifier:
    """Optional AI or heuristic classification for role detection."""
    def classify_role(self, bio: str) -> str:
        bio = bio.lower()
        if "founder" in bio or "ceo" in bio or "co-founder" in bio:
            return "Founder/Executive"
        if "developer" in bio or "engineer" in bio or "cto" in bio:
            return "Technical"
        if "student" in bio:
            return "Student"
        if "investor" in bio or "vc" in bio:
            return "Investor"
        return "Unknown"
