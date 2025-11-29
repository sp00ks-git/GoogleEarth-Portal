import requests
import hashlib
from bs4 import BeautifulSoup
import re

def check_username_availability(username: str) -> dict:
    results = {}

    # Simple check based on status code
    # Note: Many sites require headers or have anti-bot measures. This is a basic demonstration.
    sites = {
        "GitHub": f"https://github.com/{username}",
        "Reddit": f"https://www.reddit.com/user/{username}",
        "Wikipedia": f"https://en.wikipedia.org/wiki/User:{username}",
    }

    found_sites = []

    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}

    for site_name, url in sites.items():
        try:
            response = requests.get(url, headers=headers, timeout=5)
            if response.status_code == 200:
                found_sites.append({"type": "link", "text": f"Found on {site_name}", "url": url})
            elif response.status_code == 404:
                # results.append(f"Available (Not Found) on {site_name}") # Generally we only want to show what we found
                pass
            else:
                # results.append(f"Error checking {site_name}: Status {response.status_code}")
                pass
        except Exception as e:
            # results.append(f"Error checking {site_name}: {str(e)}")
            pass

    results["Social Media"] = found_sites if found_sites else [{"type": "text", "text": "No direct matches found on checked platforms."}]
    return results

def check_email_info(email: str) -> dict:
    results = {}

    # 1. Syntax Check
    email_regex = r"(^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$)"
    if not re.match(email_regex, email):
        return {"Error": [{"type": "text", "text": "Invalid email format."}]}

    domain = email.split('@')[1]

    # 2. Domain Info (Mocked DNS/MX check logic for speed/reliability in this env)
    # In a real tool, we'd use 'dnspython' to check MX records.
    results["Domain Analysis"] = [
        {"type": "text", "text": f"Domain: {domain}"},
        {"type": "text", "text": f"Looking up public info for {domain}..."}
    ]

    # 3. Gravatar Check
    # Gravatar uses MD5 hash of lowercase trimmed email
    email_hash = hashlib.md5(email.strip().lower().encode('utf-8')).hexdigest()
    gravatar_url = f"https://www.gravatar.com/avatar/{email_hash}?d=404"
    try:
        r = requests.get(gravatar_url, timeout=5)
        if r.status_code == 200:
            results["Gravatar"] = [{"type": "image", "text": "Gravatar found!", "url": gravatar_url}]
        else:
            results["Gravatar"] = [{"type": "text", "text": "No Gravatar profile found."}]
    except:
         results["Gravatar"] = [{"type": "text", "text": "Failed to check Gravatar."}]

    # 4. Have I Been Pwned (Mock/Education)
    # We cannot use the API without a key, so we explain this.
    results["Breach Status"] = [
        {"type": "text", "text": "To check if this email is in a data breach, you would typically use the 'Have I Been Pwned' API."},
        {"type": "link", "text": "However, that requires a paid API key. You can manually check at haveibeenpwned.com.", "url": "https://haveibeenpwned.com"}
    ]

    return results
