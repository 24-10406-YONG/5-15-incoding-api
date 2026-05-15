import urllib.request
import re
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = 'https://koreagoldx.co.kr/price/gold'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    html = urllib.request.urlopen(req, context=ctx).read().decode('utf-8')
    scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL | re.IGNORECASE)
    for i, s in enumerate(scripts):
        if 'api/price' in s or 'fetch' in s or '$.ajax' in s or 'chart' in s:
            print(f"--- Script {i} ---")
            print(s[:500]) # Print first 500 chars to avoid huge output, maybe find the payload
            import textwrap
            
            # search for 'data:' or 'json'
            # let's just print the lines containing 'data' or 'srch'
            for line in s.split('\n'):
                if 'data' in line.lower() or 'url' in line.lower() or 'srch' in line.lower() or 'type' in line.lower():
                    print("  ", line.strip())

except Exception as e:
    print(e)
