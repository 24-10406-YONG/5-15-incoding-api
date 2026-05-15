import urllib.request
import re
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

req = urllib.request.Request('https://koreagoldx.co.kr/price/gold', headers={'User-Agent': 'Mozilla/5.0'})
try:
    html = urllib.request.urlopen(req, context=ctx).read().decode('utf-8')
    # print URLs or potential API paths found
    print("Found potential API endpoints:")
    urls = set(re.findall(r'/[\w/.-]*api[\w/.-]*|/[a-zA-Z0-9_\.-]*ajax[a-zA-Z0-9_\.-]*|/api/[\w/-]+', html, re.IGNORECASE))
    for u in urls:
        print(u)
        
    print("\nSearch for price endpoint patterns:")
    prices = set(re.findall(r'/[\w/.-]*price[\w/.-]*', html, re.IGNORECASE))
    for p in prices:
        print(p)
except Exception as e:
    print(e)
