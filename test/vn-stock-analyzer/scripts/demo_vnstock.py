"""Bước 1 - Kiểm tra vnstock: lấy dữ liệu VCB, in 5 dòng đầu/cuối, dtypes và shape.

Chạy:            python scripts/demo_vnstock.py
Chạy + ghi lại:  python scripts/demo_vnstock.py --save   (ghi output THẬT vào cuối file này)
"""
import contextlib
import io
import sys
from datetime import date, timedelta

import pandas as pd
from vnstock import Vnstock

MARKER = "# ----- OUTPUT THẬT -----"


def main():
    end, start = date.today(), date.today() - timedelta(days=180)
    df, errors = None, []
    for source in ["VCI", "TCBS"]:
        try:
            stock = Vnstock().stock(symbol="VCB", source=source)
            df = stock.quote.history(start=start.isoformat(), end=end.isoformat(), interval="1D")
            if df is not None and len(df):
                print(f"[nguồn: {source}]")
                break
        except (Exception, SystemExit) as e:  # vnstock đôi khi gọi sys.exit()
            errors.append(f"{source}: {e}")
    if df is None or not len(df):
        print("Không lấy được dữ liệu:", errors)
        return
    pd.set_option("display.width", 120)
    print(df.head()); print(df.tail()); print(df.dtypes); print(df.shape)


if __name__ == "__main__":
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        main()
    out = buf.getvalue()
    print(out)
    if "--save" in sys.argv:
        path = __file__
        src = open(path, encoding="utf-8").read().split(MARKER)[0].rstrip()
        block = "\n".join("# " + ln for ln in out.splitlines())
        open(path, "w", encoding="utf-8").write(f"{src}\n\n\n{MARKER}\n{block}\n")
        print("Đã ghi output vào cuối file.")

# Chưa có output thật: file này chưa được chạy với kết nối mạng.
# Chạy `python scripts/demo_vnstock.py --save` để ghi output thật vào đây.
