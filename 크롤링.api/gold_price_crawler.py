import urllib.request
import json
import ssl
from datetime import datetime, timedelta

def fetch_gold_price(years=1):
    url = 'https://koreagoldx.co.kr/api/price/chart/list'
    
    # SSL 인증서 검증 무시 (필요시)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365 * years)
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
        'Content-Type': 'application/json'
    }
    
    # API에 보낼 파라미터 구성
    data = {
        "srchDt": "1Y" if years == 1 else "ALL",
        "type": "Au",
        "dataDateStart": start_date.strftime("%Y.%m.%d"),
        "dataDateEnd": end_date.strftime("%Y.%m.%d")
    }
    
    # JSON 인코딩
    json_data = json.dumps(data).encode('utf-8')
    req = urllib.request.Request(url, data=json_data, headers=headers, method='POST')
    
    try:
        print(f"[{start_date.strftime('%Y.%m.%d')} ~ {end_date.strftime('%Y.%m.%d')}] 금 시세 데이터를 가져오는 중...")
        response = urllib.request.urlopen(req, context=ctx)
        result = response.read().decode('utf-8')
        
        data_json = json.loads(result)
        price_list = data_json.get('list', [])
        
        if not price_list:
            print("데이터를 찾을 수 없습니다.")
            return None
            
        print(f"총 {len(price_list)}건의 데이터를 성공적으로 가져왔습니다.")
        
        print("\n최근 5일치 시세 (순금):")
        print("--------------------------------------------------")
        print(f"{'날짜':<20} | {'내가 살 때(순금)':<15} | {'내가 팔 때(순금)':<15}")
        print("--------------------------------------------------")
        
        # 최신 데이터 5건만 출력 (API 응답 배열의 맨 앞이 가장 최신데이터라고 가정)
        for row in price_list[:5]:
            date = row.get('date', '')
            # s_pure: 내가 살 때 (순금)
            # p_pure: 내가 팔 때 (순금)
            s_pure = row.get('s_pure', 0)
            p_pure = row.get('p_pure', 0)
            print(f"{date:<20} | {s_pure:<15,}원 | {p_pure:<15,}원")
            
        # Excel 로 저장하는 로직
        filename = 'gold_price_1year.xlsx'
        try:
            import openpyxl
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "금시세"
            
            # 헤더 작성
            ws.append(['날짜', '내가 살 때(순금)', '내가 팔 때(순금)', '내가 살 때(18K)', '내가 팔 때(18K)', '내가 살 때(14K)', '내가 팔 때(14K)'])
            for row in price_list:
                ws.append([
                    row.get('date', ''),
                    row.get('s_pure', 0), row.get('p_pure', 0),
                    row.get('s_18k', 0), row.get('p_18k', 0),
                    row.get('s_14k', 0), row.get('p_14k', 0)
                ])
            wb.save(filename)
            print(f"\n데이터가 '{filename}' 엑셀 파일로 성공적으로 저장되었습니다.")
        except ImportError:
            print(f"\n[알림] 엑셀 파일({filename})로 저장하려면 'openpyxl' 라이브러리가 필요합니다.")
            print("명령 프롬프트(터미널)에서 아래 명령어를 입력해 설치해주세요:")
            print("pip install openpyxl")
            print("설치 후 코드를 다시 실행하면 엑셀 파일이 생성됩니다.")
        
        return price_list
        
    except Exception as e:
        print(f"데이터를 가져오는 중 오류가 발생했습니다: {e}")
        return None

if __name__ == "__main__":
    fetch_gold_price(years=1)
