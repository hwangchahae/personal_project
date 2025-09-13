import osmnx as ox
import pandas as pd
from shapely import wkb
from pathlib import Path

# 강남역 중심 좌표 (위도, 경도)
CENTER_LAT, CENTER_LON = 37.4979, 127.0276
RADIUS_M = 5000  # 반경 5km

# 출력 경로
DATA_DIR = Path("data")
PROCESSED = DATA_DIR / "processed"
DOCS = Path("docs")
PROCESSED.mkdir(parents=True, exist_ok=True)
DOCS.mkdir(parents=True, exist_ok=True)

print("Dirs:", PROCESSED.resolve(), DOCS.resolve())

ox.settings.log_console = True
ox.settings.use_cache = True  # 재실행 시 빠르게

# 강남역 중심, 반경 5km, 자동차용 도로망만
G = ox.graph_from_point(
    (CENTER_LAT, CENTER_LON), dist=RADIUS_M, network_type="drive", simplify=True
)

# 원본 그래프(위경도)도 기록
ox.save_graphml(G, PROCESSED / "gangnam_5km_raw.graphml")
print("Raw graph saved.")


# 지역에 맞는 투영 좌표계로 자동 변환 (미터 단위)
G_proj = ox.project_graph(G)

# 노드/엣지 GeoDataFrame으로 변환
nodes_gdf, edges_gdf = ox.graph_to_gdfs(G_proj, nodes=True, edges=True, fill_edge_geometry=True)

edges_gdf = edges_gdf.reset_index()  # (u, v, key) 인덱스를 컬럼으로
edges_gdf.rename(columns={"length": "length_m"}, inplace=True)

print("Edges columns:", list(edges_gdf.columns))
print("Edges count:", len(edges_gdf))


# 결정적 edge_id 생성
edges_gdf["edge_id"] = edges_gdf.apply(lambda r: f"e_{int(r['u'])}_{int(r['v'])}_{int(r['key'])}", axis=1)

# geometry → WKB(hex) 문자열
edges_gdf["geom_wkb"] = edges_gdf["geometry"].apply(lambda g: wkb.dumps(g, hex=True))

# 스키마 컬럼만 선택
df_edges = edges_gdf[["edge_id", "u", "v", "length_m", "geom_wkb"]].copy()

# 타입 정리(필요 시 정수 캐스팅)
df_edges["u"] = df_edges["u"].astype("int64")
df_edges["v"] = df_edges["v"].astype("int64")
df_edges["length_m"] = df_edges["length_m"].astype("float64")

df_edges.head(3)

# 검증
assert df_edges["edge_id"].is_unique, "edge_id가 유일하지 않습니다."
assert (df_edges["length_m"] > 0).all(), "length_m에 0 이하 값이 있습니다."

summary = {
    "edges_count": len(df_edges),
    "length_mean_m": float(df_edges["length_m"].mean()),
    "length_median_m": float(df_edges["length_m"].median()),
    "length_min_m": float(df_edges["length_m"].min()),
    "length_max_m": float(df_edges["length_m"].max()),
}
summary


# parquet 저장
out_path = PROCESSED / "edges.parquet"
df_edges.to_parquet(out_path, index=False)  # 기본 snappy 압축
print("Saved:", out_path.resolve())


# 통계/기록 문서생성
bbox = ox.utils_geo.bbox_from_point((CENTER_LAT, CENTER_LON), dist=RADIUS_M)
doc = f"""# Day1 Graph Stats (Gangnam {RADIUS_M/1000:.1f}km)

- center: ({CENTER_LAT}, {CENTER_LON})
- radius_m: {RADIUS_M}
- edges_count: {summary['edges_count']}
- length_mean_m: {summary['length_mean_m']:.2f}
- length_median_m: {summary['length_median_m']:.2f}
- length_min_m: {summary['length_min_m']:.2f}
- length_max_m: {summary['length_max_m']:.2f}
- crs: projected (meters), saved Parquet geometry=WKB (WGS84 lon/lat not stored here)
- file: {out_path}
"""

(DOCS / "day1_graph_stats.md").write_text(doc, encoding="utf-8")
print("Wrote docs/day1_graph_stats.md")
