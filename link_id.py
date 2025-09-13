import xml.etree.ElementTree as ET
import datetime
import requests
import pandas as pd
import time
import os
from dotenv import load_dotenv

load_dotenv()
KEY = os.getenv("SEOUL_TOPIS_API_KEY")

def get_traffic_data(start_index=1, end_index=1000, axis_cd=None):
    TYPE = "xml"
    SERVICE = "LinkWithLoad"

    if axis_cd:
        url = f"http://openapi.seoul.go.kr:8088/{KEY}/{TYPE}/{SERVICE}/{start_index}/{end_index}/{axis_cd}"
    else:
        url = f"http://openapi.seoul.go.kr:8088/{KEY}/{TYPE}/{SERVICE}/{start_index}/{end_index}"

    try:
        print(f"API 호출: {url}")
        resp = requests.get(url, timeout=30)
        if resp.status_code == 200:
            return resp.text
        print(f"오류: {resp.status_code} - {resp.text[:200]}")
        return None
    except Exception as e:
        print(f"네트워크 오류: {e}")
        return None

def parse_traffic_xml(xml_data):
    try:
        root = ET.fromstring(xml_data)

        total_count = root.find('list_total_count')
        if total_count is not None:
            print(f"전체 데이터 건수: {total_count.text}")

        result = root.find('RESULT')
        if result is not None:
            code = result.findtext('CODE', default='')
            message = result.findtext('MESSAGE', default='')
            print(f"결과: {code} - {message}")

        rows = []
        for row in root.findall('.//row'):
            d = {child.tag: child.text for child in row}
            rows.append(d)
        return pd.DataFrame(rows)
    except ET.ParseError as e:
        print(f"XML 파싱 오류: {e}")
        return None

# === 배치 수집 ===
print("=== 방법 2: 배치로 나누어서 가져오기 ===")
all_data = []
batch_size = 100
max_batches = 10

for i in range(max_batches):
    start = i * batch_size + 1
    end   = (i + 1) * batch_size
    print(f"배치 {i+1}: {start}~{end}")

    xml_data = get_traffic_data(start_index=start, end_index=end)  
    if not xml_data:
        print("  -> 응답 없음, 중단")
        break

    df_batch = parse_traffic_xml(xml_data)
    if df_batch is not None and not df_batch.empty:
        all_data.append(df_batch)
        print(f"  -> {len(df_batch)}건 수집")
        # 반환 건수가 배치 크기보다 작으면 다음 페이지 없음으로 판단하고 종료(옵션)
        if len(df_batch) < batch_size:
            print("  -> 마지막 배치로 판단, 중단")
            break
    else:
        print("  -> 데이터 없음, 중단")
        break

if all_data:
    df_combined = pd.concat(all_data, ignore_index=True)
    print(f"\n총 수집된 데이터: {len(df_combined)}건")
    now = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"seoul_traffic_batch_{now}.csv"
    df_combined.to_csv(filename, index=False, encoding='utf-8-sig')
    print(f"데이터가 {filename}로 저장되었습니다.")
else:
    print("수집된 데이터가 없습니다.")
