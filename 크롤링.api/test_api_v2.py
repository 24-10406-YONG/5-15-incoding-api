import urllib.request
import json
import ssl
from datetime import datetime, timedelta

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = 'https://koreagoldx.co.kr/api/price/chart/list'
headers = {
    'User-Agent': 'Mozilla/5.0',
    'Content-Type': 'application/json'
}

end_date = datetime.now()
start_date = end_date - timedelta(days=365)

data = {
    "srchDt": "1Y",
    "type": "Au",
    "dataDateStart": start_date.strftime("%Y.%m.%d"),
    "dataDateEnd": end_date.strftime("%Y.%m.%d")
}

req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')

try:
    response = urllib.request.urlopen(req, context=ctx)
    result = response.read().decode('utf-8')
    data_json = json.loads(result)
    print("API Success!")
    print(f"Number of records: {len(data_json.get('list', []))}")
    if data_json.get('list'):
        print("First record:", data_json['list'][0])
except Exception as e:
    print(f"POST JSON Failed: {e}")
