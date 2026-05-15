import urllib.request
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = 'https://koreagoldx.co.kr/api/price/chart/list'
headers = {
    'User-Agent': 'Mozilla/5.0',
    'Content-Type': 'application/json',
    'Accept': 'application/json'
}

data = {
    "srchDt": "1Y"
}

req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')

try:
    response = urllib.request.urlopen(req, context=ctx)
    result = response.read().decode('utf-8')
    print("Method POST + JSON data:")
    print(result[:500])
except Exception as e:
    print(f"POST JSON Failed: {e}")

try:
    req = urllib.request.Request(url, headers=headers, method='GET')
    response = urllib.request.urlopen(req, context=ctx)
    result = response.read().decode('utf-8')
    print("Method GET:")
    print(result[:500])
except Exception as e:
    print(f"GET Failed: {e}")
