import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import instaloader
import browser_cookie3

def main():
    print("=======================================")
    print("[Instagram] Chrome Cookie Importer")
    print("=======================================")
    
    # Load env
    BASE_DIR = Path(__file__).resolve().parent
    load_dotenv(BASE_DIR / ".env")
    
    username = os.environ.get("IG_USERNAME")
    
    if not username:
        print("Error: IG_USERNAME not set in .env")
        sys.exit(1)
        
    print(f"[*] Extracting Instagram cookies from Chrome for user: {username}...")
    
    try:
        # Extract cookies specifically for instagram.com from Chrome
        cj = browser_cookie3.chrome(domain_name='instagram.com')
        
        L = instaloader.Instaloader()
        # Inject cookies into instaloader's session
        L.context._session.cookies.update(cj)
        
        # Test if the cookies actually work
        print("[*] Testing login with extracted cookies...")
        try:
            L.context.username = username
            L.get_profile(username)
            print(f"[SUCCESS] Successfully verified Chrome session for {username}!")
            
            # Save the session to file so the main scraper can use it
            L.save_session_to_file(username)
            print("[SUCCESS] Session saved! You can now run the Audecy AI Lead Engine.")
            
        except instaloader.exceptions.ConnectionException as e:
            print(f"[ERROR] Cookies extracted but Instagram rejected them: {e}")
            print("Make sure you are actively logged into Instagram on Chrome.")
            
    except browser_cookie3.BrowserCookieError as e:
        print(f"[ERROR] Could not read Chrome cookies: {e}")
        print("Please close Chrome completely and try again, or ensure you are logged into Instagram on Chrome.")
    except Exception as e:
        print(f"[ERROR] An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
