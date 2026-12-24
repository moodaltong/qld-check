"""
매일 미국장 마감 후 QQQ(2년치), QLD(1년치), ^VXN/^VIX 공포지수를 수집해
GitHub Pages 웹 앱(index.html)이 바로 읽을 수 있는 data.json 파일을 생성합니다.
"""
import json
from datetime import datetime, timezone, timedelta
import yfinance as yf


def extract_close_series(df):
    """최신 yfinance MultiIndex 컬럼 구조에도 안전하게 종가 Series 추출"""
    if df is None or df.empty:
        return None
    close = df["Close"]
    if hasattr(close, "columns"):
        close = close.iloc[:, 0]
    return close.dropna()


def main():
    qqq_df = yf.download("QQQ", period="2y", interval="1d", progress=False)
    qld_df = yf.download("QLD", period="1y", interval="1d", progress=False)
    vxn_df = yf.download("^VXN", period="1mo", interval="1d", progress=False)

    voo_df = yf.download("VOO", period="2y", interval="1d", progress=False)
    upro_df = yf.download("UPRO", period="1y", interval="1d", progress=False)
    vix_df = yf.download("^VIX", period="1mo", interval="1d", progress=False)

    qqq_close = extract_close_series(qqq_df)
    if qqq_close is None or len(qqq_close) < 120:
        raise RuntimeError("QQQ 데이터를 충분히 가져오지 못했습니다.")

    qqq_rows = [
        {"date": idx.strftime("%Y-%m-%d"), "close": round(float(val), 2)}
        for idx, val in qqq_close.items()
    ]

    qld_close = extract_close_series(qld_df)
    qld_price = round(float(qld_close.iloc[-1]), 2) if qld_close is not None and len(qld_close) else 77.10
    qld_high52 = round(float(qld_close.max()), 2) if qld_close is not None and len(qld_close) else 101.62

    vix_close = extract_close_series(vix_df)
    vix_val = round(float(vix_close.iloc[-1]), 2) if vix_close is not None and len(vix_close) else None

    vxn_val = None
    vxn_label = "VXN"
    vxn_close = extract_close_series(vxn_df)
    if vxn_close is not None and len(vxn_close):
        vxn_val = round(float(vxn_close.iloc[-1]), 2)
    elif vix_val is not None:
        vxn_val = vix_val
        vxn_label = "VIX"

    voo_close = extract_close_series(voo_df)
    voo_rows = [
        {"date": idx.strftime("%Y-%m-%d"), "close": round(float(val), 2)}
        for idx, val in voo_close.items()
    ] if voo_close is not None and len(voo_close) >= 120 else []

    upro_close = extract_close_series(upro_df)
    upro_price = round(float(upro_close.iloc[-1]), 2) if upro_close is not None and len(upro_close) else None
    upro_high52 = round(float(upro_close.max()), 2) if upro_close is not None and len(upro_close) else None

    kst = timezone(timedelta(hours=9))
    payload = {
        "updatedAt": datetime.now(kst).strftime("%Y-%m-%d %H:%M KST"),
        "qqqRows": qqq_rows,
        "qldPrice": qld_price,
        "qldHigh52": qld_high52,
        "vxn": vxn_val,
        "vxnLabel": vxn_label,
        "vooRows": voo_rows,
        "uproPrice": upro_price,
        "uproHigh52": upro_high52,
        "vix": vix_val,
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)

    print(
        f"완료: QQQ {len(qqq_rows)}일(${qqq_rows[-1]['close']}), "
        f"VOO {len(voo_rows)}일, {vxn_label}={vxn_val}, VIX={vix_val}"
    )


if __name__ == "__main__":
    main()
