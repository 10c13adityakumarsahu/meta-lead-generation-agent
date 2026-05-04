class Memory:
    def __init__(self):
        self.successful_hashtags = set()
        self.successful_leads = []
        self.visited_accounts = set()

    def add_successful_lead(self, lead_data: dict):
        self.successful_leads.append(lead_data)
        self.visited_accounts.add(lead_data["username"])
        if lead_data.get("source_type") == "hashtag":
            self.successful_hashtags.add(lead_data["source_value"])

    def mark_visited(self, username: str):
        self.visited_accounts.add(username)

    def is_visited(self, username: str) -> bool:
        return username in self.visited_accounts

    def get_recent_successes(self, limit=5):
        return self.successful_leads[-limit:]
