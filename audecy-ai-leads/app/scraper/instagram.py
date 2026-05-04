import random
import time
import sys
import os
from pathlib import Path
import instaloader

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

from app.config import DELAY_MIN, DELAY_MAX

class InstagramScraper:
    def __init__(self):
        self.L = instaloader.Instaloader(
            sleep=True,
            quiet=True,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        )
        self.username = os.environ.get("IG_USERNAME")
        self.password = os.environ.get("IG_PASSWORD")
        
        self.is_logged_in = False
        self._login()

    def _login(self):
        if self.username and self.password:
            try:
                print(f"[*] Logging into Instagram as {self.username}...")
                self.L.login(self.username, self.password)
                self.is_logged_in = True
                print("[+] Login successful.")
            except Exception as e:
                print(f"[!] Login failed: {e}. Scraping may be limited.")
        else:
            print("[!] IG_USERNAME and IG_PASSWORD not set in .env. Using anonymous mode (very limited).")

    def _delay(self):
        """Randomized delay to avoid detection."""
        delay_time = random.uniform(DELAY_MIN, DELAY_MAX)
        print(f"[*] Sleeping for {delay_time:.2f}s to avoid rate limits...")
        time.sleep(delay_time)

    def scrape_hashtag(self, tag: str, limit: int):
        self._delay()
        clean_tag = tag.strip('#')
        print(f"[*] Scraping real hashtag #{clean_tag} (limit {limit})...")
        
        scraped_posts = []
        try:
            # Fetch the hashtag
            hashtag = instaloader.Hashtag.from_name(self.L.context, clean_tag)
            
            # Iterate through recent posts
            count = 0
            for post in hashtag.get_recent_posts():
                if count >= limit:
                    break
                    
                # We need user details. Note: Getting profile takes an extra request.
                profile = post.owner_profile
                
                # Exclude private profiles
                if profile.is_private:
                    continue
                    
                scraped_posts.append({
                    "username": profile.username,
                    "bio": profile.biography,
                    "post_link": f"https://instagram.com/p/{post.shortcode}",
                    "caption": post.caption if post.caption else "",
                    "source_type": "hashtag",
                    "source_value": tag
                })
                
                count += 1
                self._delay() # Sleep between individual posts to be safe
                
        except instaloader.exceptions.InstaloaderException as e:
            print(f"[!] Instaloader error on {tag}: {e}")
            
        return scraped_posts

    def scrape_post_comments(self, post_url: str):
        # Implementation for comments can be added later
        self._delay()
        return []

    def scrape_profile(self, username: str):
        self._delay()
        try:
            profile = instaloader.Profile.from_username(self.L.context, username)
            return {
                "username": profile.username,
                "bio": profile.biography,
                "profile_url": f"https://instagram.com/{profile.username}"
            }
        except Exception as e:
            print(f"[!] Failed to scrape profile {username}: {e}")
            return None
