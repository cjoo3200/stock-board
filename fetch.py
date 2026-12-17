# 보유·관심 종목의 장중 5분봉을 받아 data.json으로 저장 (GitHub Actions가 주기적으로 실행)
import json, datetime as dt
import yfinance as yf

BOARD = [
  ("지수", [("^KS11","코스피"),("^KQ11","코스닥"),("^GSPC","S&P 500"),("^NDX","나스닥 100")]),
  ("국내 보유", [
    ("000100.KS","유한양행"),
    ("196170.KQ","알테오젠"),("328130.KQ","루닛"),("028300.KQ","HLB"),("0126Z0.KS","삼성에피스홀딩스"),
    ("005930.KS","삼성전자"),("000660.KS","SK하이닉스"),("394280.KQ","오픈엣지테크놀로지"),
    ("329180.KS","HD현대중공업"),("079550.KS","LIG D&A"),("047810.KS","한국항공우주"),
    ("112610.KS","CS윈드"),("373220.KS","LG에너지솔루션"),
    ("012330.KS","현대모비스"),("005490.KS","POSCO홀딩스"),("010130.KS","고려아연"),
    ("175330.KS","JB금융지주"),("024110.KS","기업은행"),
    ("035420.KS","NAVER"),("462870.KS","시프트업"),
    ("010950.KS","S-Oil"),("003920.KS","남양유업"),]),
  ("미국 보유·관심", [
    ("CPNG","Coupang"),("GOOGL","알파벳A"),("UPRO","UPRO"),("BABA","Alibaba"),("IAUM","금"),
    ("SNOW","스노우플레이크"),("CRWD","CrowdStrike"),("SPCX","스페이스X"),])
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
                # 장 시작 후 경과 분(x축 고정용): 한국 09:00, 미국 09:30 개장, 둘 다 390분
                kr = sym.endswith((".KS", ".KQ")) or sym in ("^KS11", "^KQ11")
                tz, open_min = ("Asia/Seoul", 540) if kr else ("America/New_York", 570)
                idx = today.index.tz_convert(tz) if today.index.tz is not None else today.index
                rec["len"] = 390
                rec["pts"] = [[int(t.hour * 60 + t.minute - open_min), round(float(v), 4)]
                              for t, v in zip(idx, today.values)]
                rec["last"] = rec["pts"][-1][1] if rec["pts"] else None
                rec["prev"] = round(float(prev.iloc[-1]), 4) if len(prev) else (rec["pts"][0][1] if rec["pts"] else None)
        except Exception as e:
            rec["error"] = str(e)[:200]
        g["items"].append(rec)
    out["groups"].append(g)

# 환율 (텍스트 표시용): 일봉 마지막 값과 전일 값
FX = [("KRW=X","원/달러",1),("EURKRW=X","원/유로",1),("JPYKRW=X","원/100엔",100),("CADKRW=X","원/캐나다달러",1)]
out["fx"] = []
for sym, name, mult in FX:
    rec = {"name": name, "last": None, "prev": None}
    try:
        df = yf.download(sym, period="5d", interval="1d", progress=False, auto_adjust=False)
        c = df["Close"]
        if hasattr(c, "columns"):
            c = c.iloc[:, 0]
        c = c.dropna()
        if len(c):
            rec["last"] = round(float(c.iloc[-1]) * mult, 2)
        if len(c) > 1:
            rec["prev"] = round(float(c.iloc[-2]) * mult, 2)
    except Exception as e:
        rec["error"] = str(e)[:200]
    out["fx"].append(rec)

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
print("ok")
