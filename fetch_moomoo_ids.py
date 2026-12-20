#!/usr/bin/env python3
"""data.json 内の全ティッカーについて moomoo の stockId を取得し moomoo_ids.json に保存する。

既存の moomoo_ids.json にある銘柄は再取得しない（新規銘柄だけ追加取得）。
アプリで開くリンク形式:
  https://www.moomoo.com/landing?scheme=ftmm%3A%2F%2Fquote%2FstockDetail%2F{stockId}%2F1
取得できない銘柄は ids に入れず、build_static.py 側で従来のWebリンクにフォールバックする。
"""
import concurrent.futures
import gzip
import json
import pathlib
import re
import time
import urllib.request

base = pathlib.Path(__file__).parent
UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
      "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
# 米国株・ETFとして扱うマクロ項目（USDJPY / BTC-USD は除く）
MACRO_ETFS = {"SPY", "ACWI", "VIXY", "SMH", "QQQ"}


def collect_tickers():
    data = json.loads((base / "data.json").read_text(encoding="utf-8"))
    dash = data["dashboard"]
    tickers = {c["ticker"] for c in dash.get("candidates", [])}
    for q in dash.get("quotes", []):
        if q.get("grp") in ("sectorTop", "sectorEtf", "sectorMember"):
            tickers.add(q["symbol"])
        elif q.get("grp") == "macro" and q.get("symbol") in MACRO_ETFS:
            tickers.add(q["symbol"])
    for sd in dash.get("sectorDetails", []):
        for key in ("marketCapTop3", "weeklyGainersTop3", "members"):
            for q in sd.get(key) or []:
                tickers.add(q["symbol"])
        if sd.get("etf"):
            tickers.add(sd["etf"]["symbol"])
    bt = data.get("backtest") or {}
    for src in (bt, bt.get("ignition") or {}):
        for key in ("hits", "worstMisses"):
            for h in src.get(key) or []:
                tickers.add(h["ticker"])
    return sorted(t for t in tickers if t and t.replace(".", "").replace("-", "").isalnum())


def fetch_one(ticker):
    url = f"https://www.moomoo.com/ja/stock/{ticker}-US"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
    html = raw.decode("utf-8", "ignore")
    m = re.search(r'"stockCode":"' + re.escape(ticker) + r'","stockId":"(\d+)"', html)
    return m.group(1) if m else None


def main():
    ids_path = base / "moomoo_ids.json"
    ids = {}
    if ids_path.exists():
        ids = json.loads(ids_path.read_text(encoding="utf-8"))
    tickers = collect_tickers()
    todo = [t for t in tickers if t not in ids]
    print(f"tickers={len(tickers)} cached={len(tickers) - len(todo)} fetch={len(todo)}")
    failed = []
    done = 0
    # 穏やかに: 同時接続3、各リクエスト後に小休止
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        futures = {}
        for t in todo:
            futures[ex.submit(fetch_one, t)] = t
            time.sleep(0.15)
        for fut in concurrent.futures.as_completed(futures):
            t = futures[fut]
            done += 1
            try:
                sid = fut.result()
            except Exception as e:  # noqa: BLE001
                sid = None
                print(f"FAIL {t}: {e}")
            if sid:
                ids[t] = sid
            else:
                failed.append(t)
            if done % 50 == 0:
                print(f"...{done}/{len(todo)}")
                ids_path.write_text(json.dumps(ids, ensure_ascii=False, indent=1, sort_keys=True),
                                    encoding="utf-8")
    ids_path.write_text(json.dumps(ids, ensure_ascii=False, indent=1, sort_keys=True),
                        encoding="utf-8")
    have = [t for t in tickers if t in ids]
    print(f"ok={len(have)}/{len(tickers)} failed={sorted(failed)}")


if __name__ == "__main__":
    main()
