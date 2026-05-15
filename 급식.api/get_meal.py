import urllib.request
import urllib.parse
import json
import re
from datetime import datetime
import argparse

def clean_dish_name(dish_name):
    # <br/> 태그를 줄바꿈으로 변경
    dish = dish_name.replace("<br/>", "\n")
    # 알레르기 정보 숫자 및 특수기호 제거 (선택사항)
    # dish = re.sub(r'[0-9]+\.', '', dish) 
    return dish

def get_school_meal(date_str=None):
    # 자운고등학교 학교 정보
    atpt_ofcdc_sc_code = "B10" # 서울특별시교육청
    sd_schul_code = "7010703" # 자운고등학교
    
    if not date_str:
        # 날짜가 지정되지 않으면 오늘 날짜 사용
        date_str = datetime.now().strftime("%Y%m%d")
        
    url = f"https://open.neis.go.kr/hub/mealServiceDietInfo?Type=json&ATPT_OFCDC_SC_CODE={atpt_ofcdc_sc_code}&SD_SCHUL_CODE={sd_schul_code}&MLSV_YMD={date_str}"
    
    try:
        req = urllib.request.Request(url)
        response = urllib.request.urlopen(req)
        data = json.loads(response.read().decode('utf-8'))
        
        if 'mealServiceDietInfo' in data:
            row = data['mealServiceDietInfo'][1]['row']
            print(f"=== 자운고등학교 {date_str[:4]}년 {date_str[4:6]}월 {date_str[6:]}일 급식 메뉴 ===")
            for meal in row:
                meal_type = meal['MMEAL_SC_NM'] # 조식, 중식, 석식
                dish_name = meal['DDISH_NM'] # 식단명
                calorie = meal['CAL_INFO'] # 칼로리
                
                clean_dish = clean_dish_name(dish_name)
                
                print(f"\n[{meal_type}] ({calorie})")
                print(clean_dish)
        else:
            if 'RESULT' in data and data['RESULT']['CODE'] == 'INFO-200':
                print(f"{date_str[:4]}년 {date_str[4:6]}월 {date_str[6:]}일은 급식 정보가 없습니다.")
            else:
                print("급식 정보를 가져오는 중 오류가 발생했습니다:")
                print(data)
                
    except urllib.error.URLError as e:
        print(f"네트워크 오류가 발생했습니다: {e}")
    except json.JSONDecodeError:
        print("API 응답을 파싱하는데 실패했습니다.")
    except Exception as e:
        print(f"알 수 없는 오류가 발생했습니다: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='자운고등학교 급식 정보 조회 프로그램')
    parser.add_argument('-d', '--date', type=str, help='조회할 날짜 (YYYYMMDD 형식, 예: 20260515)', default=None)
    args = parser.parse_args()
    
    get_school_meal(args.date)
