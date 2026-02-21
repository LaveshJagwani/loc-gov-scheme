import requests
import sys

urls = [
    "https://eshram.gov.in/social-security-welfare-schemes",
    "https://www.myscheme.gov.in/search",
    "https://mahaegs.maharashtra.gov.in/Home/Index",
    "https://mahafood.gov.in/website/english/Home.aspx"
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

for url in urls:
    print(f"\n--- Testing {url} ---")
    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Status: {response.status_code}")
        print(f"Content Length: {len(response.text)}")
        print(f"Sample Content (first 500 chars):\n{response.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")
