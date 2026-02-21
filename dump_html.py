import requests
import os
import sys
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def save_html(url, filename):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        print(f"Fetching {url}...")
        response = requests.get(url, headers=headers, timeout=15, verify=False)
        response.raise_for_status()
        with open(filename, "w", encoding="utf-8") as f:
            f.write(response.text)
        print(f"Saved to {filename}")
    except Exception as e:
        print(f"Failed to fetch {url}: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 2:
        save_html(sys.argv[1], sys.argv[2])
    else:
        # Default behavior
        save_html("https://eshram.gov.in/social-security-welfare-schemes", "eshram.html")
        save_html("https://www.myscheme.gov.in/", "myscheme.html")
        save_html("https://mahaegs.maharashtra.gov.in/", "mahaegs.html")
        save_html("https://mahafood.gov.in/provider/%e0%a4%b0%e0%a4%be%e0%a4%9c%e0%a5%8d%e0%a4%af-%e0%a4%b8%e0%a4%b0%e0%a4%95%e0%a4%be%e0%a4%b0-mr/", "mahafood.html")
        save_html("https://dbtbharat.gov.in/", "dbt.html")
