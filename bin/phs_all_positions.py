#!/usr/bin/env python3
"""Danh mục READ-ONLY 5 tài khoản PHS (mật khẩu CHUNG = secrets/phs_flash_credentials.json).
093399/078901/193399/393399 -> FlashAPI (tiểu khoản ký quỹ bên dưới); 111282 -> Flex (secrets/phs_credentials.json)."""
import json, os, sys, tempfile
sys.path.insert(0, "/home/trido/thanhdt/WorkingClaude")
from phs_flash_api import PHSFlashClient
from phs_flex_api import FlexClient
W = "/home/trido/thanhdt/WorkingClaude/secrets/"
fl = json.load(open(W + "phs_flash_credentials.json"))
FLASH = {"093399 Đinh Tiến Thành": ("022C093399", "0101093399"),
         "078901 Đinh Tiến Sơn": ("022C078901", "0101078901"),
         "193399 Lê Kim Ngân": ("022C193399", "0101004048"),
         "393399 Đôn Nguyễn Anh Thư": ("022C393399", "0101004052")}
def table(name, rows):
    rows = [r for r in rows if r[1]]
    tot = sum(q * p for _, q, _, p in rows) or 1
    print(f"\n## {name} — thị giá {tot/1e9:.2f} tỷ")
    print("| Mã | KL | Giá vốn | Giá | Thị giá (tỷ) | Tỷ trọng | Lãi/lỗ % | Lãi/lỗ (tỷ) |\n|---|--:|--:|--:|--:|--:|--:|--:|")
    for s, q, c, p in sorted(rows, key=lambda x: -x[1] * x[3]):
        pct = f"{(p/c-1)*100:+.1f}%" if p and c else "chờ về"
        print(f"| {s} | {q:,} | {c:,} | {p:,} | {q*p/1e9:.3f} | {q*p/tot*100:.1f}% | {pct} | {q*(p-c)/1e9 if p else 0:+.3f} |")
for name, (u, acc) in FLASH.items():
    c = PHSFlashClient(username=u, password=fl["password"], env=fl["env"], eqt_account_id=acc,
                       token_cache=os.path.join(tempfile.mkdtemp(), "t.json"))
    c.login()
    table(name + f" ({acc})", [(i["symbol"], i["total"], i["costPrice"], i["basicprice"]) for i in c.get_positions(acc)])
f = FlexClient.from_credentials_file()
for a in ("0101002896", "0101002895"):
    table(f"111282 Đinh Thị Kim Liên ({a})", [(i["symbol"], i["total"], i["costPrice"], i["basicprice"]) for i in f.portfolio(a)])
