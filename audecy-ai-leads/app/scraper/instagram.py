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
                # Try loading an existing session first
                self.L.load_session_from_file(self.username)
                self.is_logged_in = True
                print(f"[+] Loaded saved session for {self.username}.")
            except FileNotFoundError:
                try:
                    print(f"[*] No saved session found. Logging into Instagram as {self.username}...")
                    self.L.login(self.username, self.password)
                    self.L.save_session_to_file()
                    self.is_logged_in = True
                    print("[+] Login successful and session saved.")
                except instaloader.exceptions.TwoFactorAuthRequiredException:
                    print("[!] Two-factor authentication required. Please run `instaloader -l username` in your terminal to login and save the session, then try again.")
                except Exception as e:
                    print(f"[!] Login failed: {e}")
                    print(f"[!] TIP: If Instagram requires a checkpoint, run `instaloader -l {self.username}` in your terminal to verify your account, or use a browser cookie import script.")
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
        print(f"[*] Crawling real Instagram posts for #{clean_tag} (limit {limit})...")
        
        scraped_posts = []
        try:
            # Crawl directly from Meta/Instagram
            hashtag = instaloader.Hashtag.from_name(self.L.context, clean_tag)
            
            count = 0
            posts_iterator = hashtag.get_top_posts()
            
            for post in posts_iterator:
                if count >= limit:
                    break
                    
                profile = post.owner_profile
                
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
                self._delay() # Sleep between posts to respect rate limits
                
        except instaloader.exceptions.InstaloaderException as e:
            print(f"[!] Meta/Instagram blocked the crawl for #{clean_tag}: {e}")
            print("[!] If you see a 403 error, Meta is aggressively blocking hashtag API access for this session.")
        except Exception as e:
            print(f"[!] Unexpected crawl error for #{clean_tag}: {e}")
            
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
