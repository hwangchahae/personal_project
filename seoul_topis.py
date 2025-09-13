import xml.etree.ElementTree as ET
import datetime
import requests
import pandas as pd
import time
import json
import os
from dotenv import load_dotenv

load_dotenv()
KEY = os.getenv("SEOUL_TOPIS_API_KEY")


df_map = pd.read_excel("./data/link_id_20250306.xlsx")

# 서비스링크 리스트 추출
service_link_ids = df_map["서비스링크"].dropna().astype(str).unique().tolist()
print("서비스링크 개수:", len(service_link_ids))


# def get_traffic_data(start_index=1, end_index=1000, link_id=None):
#     """
#     교통정보 데이터를 가져오는 함수
#     """
#     data_type = "xml"
#     service_name = "TrafficInfo"
#     link_id
    
    
#     if link_id:
#         # 특정 링크 ID가 있는 경우
#         url = f"http://openapi.seoul.go.kr:8088/{KEY}/{data_type}/{service_name}/{start_index}/{end_index}/{link_id}"
#     else:
#         # 모든 데이터를 가져오는 경우
#         url = f"http://openapi.seoul.go.kr:8088/{KEY}/{data_type}/{service_name}/{start_index}/{end_index}"
    
#     try:
#         print(f"API 호출: {url}")
#         response = requests.get(url, timeout=30)
        
#         if response.status_code == 200:
#             return response.text
#         else:
#             print(f"오류: {response.status_code} - {response.text}")
#             return None
            
#     except Exception as e:
#         print(f"네트워크 오류: {e}")
#         return None

# def parse_traffic_xml(xml_data):
#     """
#     XML 데이터를 파싱하여 DataFrame으로 변환
#     """
#     try:
#         root = ET.fromstring(xml_data)
        
#         # 전체 카운트 확인
#         total_count = root.find('list_total_count')
#         if total_count is not None:
#             print(f"전체 데이터 건수: {total_count.text}")
        
#         # 결과 메시지 확인
#         result = root.find('RESULT')
#         if result is not None:
#             code = result.find('CODE').text if result.find('CODE') is not None else ''
#             message = result.find('MESSAGE').text if result.find('MESSAGE') is not None else ''
#             print(f"결과: {code} - {message}")
        
#         # 데이터 추출
#         traffic_data = []
#         for row in root.findall('row'):
#             data_dict = {}
#             for child in row:
#                 data_dict[child.tag] = child.text
#             traffic_data.append(data_dict)
        
#         return pd.DataFrame(traffic_data)
        
#     except ET.ParseError as e:
#         print(f"XML 파싱 오류: {e}")
#         return None

# # 방법 2: 배치로 나누어서 가져오기 (데이터가 많을 경우)
# print("=== 방법 2: 배치로 나누어서 가져오기 ===")
# all_data = []
# batch_size = 100  # 한번에 100개씩
# max_batches = 10  # 최대 10번 요청 (총 1000개)

# for i in range(max_batches):
#     start_idx = i * batch_size + 1
#     end_idx = (i + 1) * batch_size
    
#     print(f"배치 {i+1}: {start_idx}~{end_idx}")
    
#     xml_data = get_traffic_data(start_index=start_idx, end_index=end_idx)
#     if xml_data:
#         df_batch = parse_traffic_xml(xml_data)
#         if df_batch is not None and not df_batch.empty:
#             all_data.append(df_batch)
#             print(f"  -> {len(df_batch)}건 수집")
#         else:
#             print("  -> 데이터 없음, 중단")
#             break
    
#     # API 호출 간격 (서버 부하 방지)
#     time.sleep(1)

# if all_data:
#     df_combined = pd.concat(all_data, ignore_index=True)
#     print(f"\n총 수집된 데이터: {len(df_combined)}건")

#     now = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
#     filename = f"seoul_traffic_batch_{now}.csv"

#     df_combined.to_csv(filename, index=False, encoding='utf-8-sig')
#     print("데이터가 {filename}로 저장되었습니다.")

# print("\n" + "="*60 + "\n")