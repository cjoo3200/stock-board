# 보유·관심 종목의 장중 5분봉을 받아 data.json으로 저장 (GitHub Actions가 주기적으로 실행)
import json, datetime as dt
import yfinance as yf

BOARD = [
  ("지수", [("^KS11","코스피"),("^KQ11","코스닥"),("^GSPC","S&P 500"),("^NDX","나스닥 100")]),
  ("국내 보유", [
    ("000100.KS","유한양행"),
    ("196170.KQ","알테오젠"),("328130.KQ","루닛"),("028300.KQ","HLB"),("0126Z0.KS","삼성에피스홀딩스")]),
    ("005930.KS","삼성전자"),("000660.KS","SK하이닉스"),("394280.KQ","오픈엣지테크놀로지")]),
    ("329180.KS","HD현대중공업"),("079550.KS","LIG D&A"),("047810.KS","한국항공우주"),
    ("112610.KS","CS윈드")]),("373220.KS","LG에너지솔루션")]),
    ("012330.KS","현대모비스"),("005490.KS","POSCO홀딩스"),("010130.KS","고려아연"),
    ("175330.KS","JB금융지주"),("024110.KS","기업은행")]),
    ("035420.KS","NAVER"),("462870.KS","시프트업")]),
    ("010950.KS","S-Oil")]),("003920.KS","남양유업")]),
  ("미국 보유·관심", [
    ("CPNG","Coupang"),("GOOGL","알파벳A"),("UPRO","UPRO"),("BABA","Alibaba"),("IAUM","금"),
    ("SNOW","스노우플레이크"),("CRWD","CrowdStrike")]),("SPCX","스페이스X"),
]

out = {"updated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"), "groups": []}
for gname, items in BOARD:
    g = {"name": gname, "items": []}
    for sym, name in items:
        rec = {"sym": sym, "name": name, "pts": [], "prev": None, "last": None, "day": None}
        try:
            df = yf.download(sym, period="5d", interval="5m", progress=False, auto_adjust=False)
            if not df.empty:
                close = df["Close"]
                if hasattr(close, "columns"):  # 멀티인덱스 대응
                    close = close.iloc[:, 0]
                close = close.dropna()
                days = sorted(set(close.index.date))
                last_day = days[-1]
                today = close[close.index.date == last_day]
                prev = close[close.index.date < last_day]
                rec["day"] = str(last_day)
                rec["pts"] = [round(float(v), 4) for v in today.values]
                rec["last"] = rec["pts"][-1] if rec["pts"] else None
                rec["prev"] = round(float(prev.iloc[-1]), 4) if len(prev) else (rec["pts"][0] if rec["pts"] else None)
        except Exception as e:
            rec["error"] = str(e)[:200]
        g["items"].append(rec)
    out["groups"].append(g)

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
print("ok")
