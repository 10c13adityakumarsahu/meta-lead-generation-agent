from app.ai.client import GeminiClient
from app.ai.prompts import get_exploration_prompt

class Explorer:
    def __init__(self, ai_client: GeminiClient, memory):
        self.ai_client = ai_client
        self.memory = memory

    def decide_next_targets(self, icp: str, default_hashtags: list) -> list:
        recent_leads = self.memory.get_recent_successes()
        if not recent_leads:
            # Fallback to defaults if no success yet
            return default_hashtags

        prompt = get_exploration_prompt(recent_leads, icp)
        ai_suggestion = self.ai_client.generate(prompt)
        
        # Parse hashtags from AI suggestion
        new_hashtags = []
        for line in ai_suggestion.split('\n'):
            line = line.strip()
            if line.startswith("HASHTAGS:"):
                tags_str = line.replace("HASHTAGS:", "")
                # Clean up and extract
                tags = [t.strip() for t in tags_str.split(",") if t.strip()]
                new_hashtags.extend(tags)
                
        if not new_hashtags:
            # Fallback if parsing failed
            return default_hashtags
            
        print(f"[*] Explorer AI suggested new targets: {new_hashtags}")
        return new_hashtags
