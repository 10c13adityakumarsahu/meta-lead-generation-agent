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
    leads_text = ""
    signal_counts = {}
    
    for l in recent_leads:
        signals = l.get('signals', [])
        signals_str = ", ".join(signals)
        source = l.get('source_value', 'Unknown')
        leads_text += f"- {l['username']} (Found via {source}) | Bio: {l['bio']} | Signals: {signals_str}\n"
        
        # Track frequency
        for s in signals:
            signal_counts[s] = signal_counts.get(s, 0) + 1
            
    # Format frequency data
    freq_text = "\n".join([f"- {k}: {v} occurrences" for k, v in sorted(signal_counts.items(), key=lambda x: x[1], reverse=True)])
        
    return f"""
You are an AI lead explorer targeting highly specific niches. Your goal is to suggest NEW hashtags to search next, based ONLY on the Ideal Customer Profile (ICP) and the frequency patterns observed in our recent successful leads.

ICP:
{icp}

Frequency Analysis of Signals in Successful Leads:
{freq_text}

Recent Successful Leads (High Score Matches):
{leads_text}

CRITICAL RULES FOR SUGGESTING HASHTAGS:
1. DO NOT suggest random, generic, or broad hashtags (e.g., #business, #tech, #startup).
2. ONLY suggest hashtags derived from the High-Frequency signals listed above. A keyword must appear frequently in our successful leads to be considered a viable new target.
3. The new hashtags MUST be strictly aligned with the ICP. If a hashtag is too broad and would bring in irrelevant profiles, DO NOT suggest it.
4. Only suggest a maximum of 3 highly-targeted hashtags.

Provide output exactly in this format:
HASHTAGS: #tag1, #tag2, #tag3
ACCOUNTS: @account1, @account2
STRATEGY: 1 sentence explaining why these specific terms were chosen based on the successful leads' patterns and frequency.
"""
