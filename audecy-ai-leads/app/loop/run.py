import sys
from pathlib import Path
import time

# Ensure app package can be imported
BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from app.config import load_icp, DEFAULT_HASHTAGS, SCORE_THRESHOLD, SCRAPE_LIMIT_PER_TAG, MAX_REQUESTS_PER_CYCLE
from app.db.models import LeadDB
from app.scraper.instagram import InstagramScraper
from app.intelligence.evaluator import Evaluator
from app.intelligence.signals import extract_signals
from app.ai.client import GeminiClient
from app.ai.prompts import get_lead_overview_prompt
from app.agent.memory import Memory
from app.agent.explorer import Explorer

def run_loop():
    print("=======================================")
    print("🚀 Starting Audecy AI Lead Engine 🚀")
    print("=======================================")
    
    db = LeadDB()
    scraper = InstagramScraper()
    ai_client = GeminiClient()
    memory = Memory()
    explorer = Explorer(ai_client, memory)
    
    # 1. Load ICP
    icp_text = load_icp()
    if not icp_text:
        print("❌ Error: icp.txt not found or empty.")
        return
    print(f"✅ Loaded ICP config: {len(icp_text)} chars")
        
    evaluator = Evaluator(icp_text)
    # 2. Seed initial targets
    for tag in DEFAULT_HASHTAGS:
        db.add_target(target_type="hashtag", target_value=tag)
    
    cycle = 1
    status_file = BASE_DIR / "engine_status.txt"
    
    while True:
        # Check engine status
        if status_file.exists() and status_file.read_text().strip() == "STOPPED":
            print("🛑 Engine is STOPPED. Waiting for Start signal from dashboard...")
            time.sleep(5)
            continue
            
        # Set running status
        status_file.write_text("RUNNING")
        # Fetch targets from DB instead of memory
        active_db_targets = db.get_active_targets(limit=3)
        current_targets = [t['target_value'] for t in active_db_targets]
        
        if not current_targets:
            print("⚠️ No active targets found in registry! Stopping loop.")
            break
            
        print(f"\n--- 🔄 Cycle {cycle} ---")
        print(f"🎯 Current Targets from Registry: {current_targets}")
        
        requests_this_cycle = 0
        
        for tag in current_targets:
            if requests_this_cycle >= MAX_REQUESTS_PER_CYCLE:
                print("⚠️ Reached max requests for this cycle. Yielding.")
                break
                
            # 3. Scrape and update registry status
            db.mark_target_scraped(tag)
            posts = scraper.scrape_hashtag(tag, SCRAPE_LIMIT_PER_TAG)
            requests_this_cycle += 1
            
            for post in posts:
                username = post["username"]
                if memory.is_visited(username):
                    continue
                    
                memory.mark_visited(username)
                
                # 4 & 5. Normalize & Extract Signals
                bio = post["bio"]
                caption = post["caption"]
                signals = extract_signals(bio + " " + caption)
                
                # 6. Score
                score = evaluator.score_lead(bio, caption)
                print(f"👤 {username} | Score: {score}")
                
                # 7. High score -> AI overview & Store
                if score >= SCORE_THRESHOLD:
                    print(f"   🔥 High score lead ({score})! Generating AI overview...")
                    prompt = get_lead_overview_prompt(bio, caption, icp_text)
                    overview = ai_client.generate(prompt)
                    
                    lead_data = {
                        "username": username,
                        "bio": bio,
                        "score": score,
                        "overview": overview,
                        "post_link": post["post_link"],
                        "source_type": post["source_type"],
                        "source_value": post["source_value"],
                        "signals": signals
                    }
                    
                    # Store in database
                    if db.insert_lead(lead_data):
                        print(f"   💾 Saved lead: {username}")
                        db.update_target_success(tag) # Update the registry count!
                        # 8. Update memory
                        memory.add_successful_lead(lead_data)
                    else:
                        print(f"   ⚠️ Duplicate lead (already in DB): {username}")
        
        # 9. AI decides next targets
        print("\n🧠 AI generating next exploration targets...")
        new_suggestions = explorer.decide_next_targets(icp_text, DEFAULT_HASHTAGS)
        
        # Add new suggestions to registry
        for tag in new_suggestions:
            if db.add_target("hashtag", tag, "pending"):
                print(f"   ➕ Added new target to registry: {tag}")
        
        # 10. Mandatory wait between cycles to avoid rate limits
        delay = 30 # Mandatory 30-second wait between full cycles
        print(f"💤 Cycle complete. Entering mandatory waiting period for {delay} seconds...")
        status_file.write_text("WAITING")
        time.sleep(delay)
        status_file.write_text("RUNNING")
            
        cycle += 1
        
    print("\n✅ Run loop finished. Top leads found:")
    for lead in db.get_top_leads(limit=3):
        print(f" - {lead['username']} (Score {lead['score']}) -> {lead['post_link']}")

if __name__ == "__main__":
    run_loop()
