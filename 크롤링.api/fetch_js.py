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
    js_urls = re.findall(r'<script[^>]*src=["\']([^"\']+)["\']', html)
    print("JS files found:")
    for j in js_urls:
        print(j)
except Exception as e:
    print(e)
