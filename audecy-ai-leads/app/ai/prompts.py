def get_lead_overview_prompt(bio: str, captions: str, icp: str) -> str:
    return f"""
You are an expert lead qualifier. Based on the Ideal Customer Profile (ICP), evaluate this lead.
ICP:
{icp}

Lead Bio:
{bio}

Lead Captions:
{captions}

Provide a short summary:
- What they are building
- Why they might need AI help or our services
- Potential pain points

Keep it extremely concise (3-4 bullet points max). Do not include any other text.
"""

def get_exploration_prompt(recent_leads: list, icp: str) -> str:
    leads_text = "\n".join([f"- {l['username']}: {l['bio']}" for l in recent_leads])
    return f"""
You are an AI lead explorer. Based on our ICP and recent successful leads, suggest new exploration targets on Instagram.

ICP:
{icp}

Recent Successful Leads:
{leads_text}

Provide output exactly in this format:
HASHTAGS: #tag1, #tag2, #tag3
ACCOUNTS: @account1, @account2
STRATEGY: 1 sentence on what to look for next.
"""
