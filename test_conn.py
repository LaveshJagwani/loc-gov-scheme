import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

urls = [
    "https://eshram.gov.in/social-security-welfare-schemes",
    "https://www.myscheme.gov.in/schemes",
    "https://mahaegs.maharashtra.gov.in/Home/Index",
    "https://mahafood.gov.in/provider/%e0%a4%95%e0%a5%87%e0%a4%82%e0%a4%a6%e0%a5%8d%e0%a4%b0-%e0%a4%b8%e0%a4%b0%e0%a4%95%e0%a4%be%e0%a4%b0-mr/"
]

for url in urls:
    print(f"Testing {url}...")
    try:
        r = requests.get(url, headers=HEADERS, timeout=10, verify=False)
        print(f"  Status: {r.status_code}, Length: {len(r.content)}")
    except Exception as e:
        print(f"  Error: {e}")
