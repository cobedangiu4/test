"""Lấy dữ liệu giá từ vnstock (đơn vị giá: nghìn đồng, 60.5 = 60.500đ)."""
import re
from datetime import date, timedelta

import pandas as pd

SOURCES = ["VCI", "TCBS"]  # nguồn chính, rồi nguồn dự phòng
_SYMBOL_RE = re.compile(r"^[A-Za-z0-9]{2,10}$")
_COLS = ["time", "open", "high", "low", "close", "volume"]


def _normalize(df: pd.DataFrame) -> pd.DataFrame:
    """Chuẩn hóa về: time (datetime), open/high/low/close/volume (số), tăng dần theo time."""
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    df = df.rename(columns={"date": "time", "tradingdate": "time", "trading_date": "time"})
    missing = [c for c in _COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Dữ liệu thiếu cột: {', '.join(missing)}")
    df = df[_COLS].copy()
    df["time"] = pd.to_datetime(df["time"])
    for c in _COLS[1:]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["open", "high", "low", "close"])
    df["volume"] = df["volume"].fillna(0)
    return df.sort_values("time").drop_duplicates("time").reset_index(drop=True)


def _fetch_one(symbol: str, source: str, start: str, end: str) -> pd.DataFrame:
    from vnstock import Vnstock  # import muộn để lỗi cài đặt không làm sập cả app

    stock = Vnstock().stock(symbol=symbol, source=source)
    return stock.quote.history(start=start, end=end, interval="1D")


def fetch_history(symbol: str, days: int = 700) -> pd.DataFrame:
    """Lấy ~`days` ngày lịch. Thử lần lượt các nguồn; lỗi thì raise ValueError (tiếng Việt)."""
    symbol = (symbol or "").strip().upper()
    if not _SYMBOL_RE.match(symbol):
        raise ValueError(f"Mã '{symbol}' không hợp lệ (chỉ gồm chữ/số, 2–10 ký tự).")
    end = date.today()
    start = end - timedelta(days=days)
    errors = []
    for source in SOURCES:
        try:
            raw = _fetch_one(symbol, source, start.isoformat(), end.isoformat())
            if raw is None or len(raw) == 0:
                errors.append(f"{source}: không có dữ liệu")
                continue
            return _normalize(raw)
        except (Exception, SystemExit) as e:  # vnstock đôi khi gọi sys.exit() khi bị giới hạn request
            errors.append(f"{source}: {type(e).__name__} {str(e)[:120]}")
    raise ValueError(
        f"Không lấy được dữ liệu cho mã '{symbol}'. Hãy kiểm tra mã có thuộc HOSE không, "
        f"hoặc thử lại sau ít phút (có thể bị giới hạn request). Chi tiết: " + " | ".join(errors)
    )
