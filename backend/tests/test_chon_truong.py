"""Kiểm thử "chọn trường cần lấy": trường không chọn -> không hỏi AI, để trống, Excel vẫn đủ 23 cột;
chọn thêm trường sau -> "Chạy AI phần còn thiếu" chỉ chạy lại hồ sơ cần. Tự bật / tắt server_gia.py ở cổng 8767:

    python tests/test_chon_truong.py <thư mục dữ liệu thử> <thư mục tạm>
"""

import io
import shutil
import subprocess
import sys
import time
from pathlib import Path

import requests
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
BASE = "http://127.0.0.1:8767/api"
TESTDATA = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
DATA = WORK / "data_chon_truong"
s = requests.Session()
s.trust_env = False
failed = 0


def check(cond, msg):
    global failed
    print(("  OK  " if cond else "  SAI ") + msg)
    failed += not cond


def call(method, path, ok=True, **kw):
    r = s.request(method, BASE + path, timeout=120, **kw)
    if ok and r.status_code >= 400:
        raise SystemExit(f"LỖI {method} {path}: {r.status_code} {r.text[:400]}")
    return r


def wait(hid, timeout=90):
    t0 = time.time()
    while time.time() - t0 < timeout:
        d = call("GET", f"/ho-so/{hid}").json()
        if d["trang_thai"] in ("xong", "loi") and not (d["tien_do"] and not d["tien_do"]["done"]):
            return d
        time.sleep(0.3)
    return d


shutil.rmtree(DATA, ignore_errors=True)
proc = subprocess.Popen([sys.executable, str(HERE / "server_gia.py"), str(DATA), str(TESTDATA), "8767", "0.01", "0.05"],
                        stdout=open(WORK / "server_chon_truong.log", "w"), stderr=subprocess.STDOUT)
try:
    for _ in range(50):
        try:
            if s.get(BASE + "/health", timeout=1).ok:
                break
        except requests.RequestException:
            time.sleep(0.2)

    sch = call("GET", "/schema").json()["chon_truong"]
    check([g["id"] for g in sch["goi"]] == ["nhanh_nhat", "co_ban", "day_du"], "có 3 gói trường")
    khac = [c["id"] for c in sch["cot_khac"]]
    check(len(sch["truong"]) == 6 and len(khac) == 16, f"6 nhóm đọc từ văn bản (7 cột) + 16 cột khác ({len(khac)})")
    check("nguoi_ky" not in [t["id"] for t in sch["truong"]], "không còn nhóm Người ký (không thuộc 23 cột)")

    # 1) Gói "Nhanh nhất": không gọi AI
    nhanh = next(g for g in sch["goi"] if g["id"] == "nhanh_nhat")["truong"] + khac
    hid = call("POST", "/ho-so", json={"ho_so": {"ma_ho_so": "CT.01"}, "truong": nhanh}).json()["id"]
    with open(TESTDATA / "ho_so_dai.pdf", "rb") as f:
        call("POST", f"/ho-so/{hid}/pdf", files={"file": ("ho_so_dai.pdf", f, "application/pdf")})
    call("POST", f"/ho-so/{hid}/xu-ly", json={"ranh_gioi": [1, 3, 5]})
    d = wait(hid)
    check(d["trang_thai"] == "xong", f"xử lý xong ({d['trang_thai']} {d.get('loi')})")
    check(d["truong"] == nhanh, f"hồ sơ nhớ trường đã chọn: {d['truong']}")
    check(call("GET", "/test/ai-calls").json() == [], "gói Nhanh nhất: không gọi AI lần nào")
    docs = d["tai_lieu"]
    check(all(x["ai_trang_thai"] == "khong_can" for x in docs), "tài liệu đánh dấu 'không cần AI'")
    check(any(x["ten_loai_tai_lieu"] for x in docs), "vẫn có tên loại (luật đọc)")
    check(all(not x["co_quan_ban_hanh"] and not x["trich_yeu_noi_dung"] and not x["tu_khoa"] for x in docs),
          "cơ quan / trích yếu / từ khóa để trống")
    check(not any("trích yếu" in x["can_kiem_tra"].lower() for x in docs), "không cảnh báo thiếu trường không chọn")
    lst = call("GET", "/ho-so").json()["ho_so"]
    check(next(r for r in lst if r["id"] == hid)["chua_ai"] == 0, "không bị tính là 'chưa AI'")

    r = call("GET", f"/ho-so/{hid}/xuat/xlsx")
    ws = load_workbook(io.BytesIO(r.content)).active
    header = [c.value for c in ws[1]]
    check(len(header) == 23, f"Excel vẫn đủ 23 cột ({len(header)})")
    col = header.index("Trích yếu nội dung")
    check(all(not row[col].value for row in ws.iter_rows(min_row=2)), "cột Trích yếu để trống")

    # 2) Đổi sang "Cơ bản" rồi "Chạy AI phần còn thiếu": AI chỉ hỏi cơ quan + trích yếu
    co_ban = next(g for g in sch["goi"] if g["id"] == "co_ban")["truong"] + khac
    call("PUT", f"/ho-so/{hid}", json={"truong": co_ban})
    n = call("POST", "/hang-doi/them", json={"ids": [hid], "chi_chua_ai": True}).json()["da_xep"]
    check(n == 1, f"chọn thêm trường -> xếp lại hồ sơ ({n})")
    d = wait(hid)
    calls = call("GET", "/test/ai-calls").json()
    check(len(calls) == 3 and all({"co_quan", "trich_yeu"} <= set(c) and "tu_khoa" not in c
                                  for c in calls), f"AI chỉ hỏi trường đã chọn: {calls}")
    check(any(x["co_quan_ban_hanh"] for x in d["tai_lieu"]), "có cơ quan ban hành")
    check(all(not x["tu_khoa"] for x in d["tai_lieu"]), "từ khóa vẫn trống")

    # 3) Không đổi gì -> không chạy lại
    n = call("POST", "/hang-doi/them", json={"ids": [hid], "chi_chua_ai": True}).json()["da_xep"]
    check(n == 0, f"đủ trường rồi -> không xếp lại ({n})")

    # 4) Đầy đủ -> chạy AI lại cho trường mới
    call("PUT", f"/ho-so/{hid}", json={"truong": None})
    n = call("POST", "/hang-doi/them", json={"ids": [hid], "chi_chua_ai": True}).json()["da_xep"]
    check(n == 1, f"chọn đầy đủ -> xếp lại ({n})")
    d = wait(hid)
    check(any(x["tu_khoa"] for x in d["tai_lieu"]), "có từ khóa")
    calls = call("GET", "/test/ai-calls").json()[3:]
    check(len(calls) == 3 and all("tu_khoa" in c and "nguoi_ky" not in c for c in calls),
          f"AI hỏi đủ trường, không hỏi người ký: {calls}")

    # 5) Hồ sơ tạo không kèm trường (như bản cũ) -> đầy đủ
    h2 = call("POST", "/ho-so", json={"ho_so": {"ma_ho_so": "CT.02"}}).json()
    check(h2["truong"] == [t["id"] for t in sch["truong"]] + khac, "không chọn -> đầy đủ")

    # 6) Bỏ tick cột khác -> cột đó trống khi xuất (Excel 1 hồ sơ, CSV, Excel gộp), không chạy lại
    bo = ["thoi_han_luu_tru", "ma_luu_tru_tai_lieu", "ngon_ngu"]
    d0 = call("GET", f"/ho-so/{hid}").json()
    check(all(x["ma_luu_tru_tai_lieu"] and x["ngon_ngu"] for x in d0["tai_lieu"]), "trước khi bỏ: cột khác có giá trị")
    call("PUT", f"/ho-so/{hid}", json={"truong": [t for t in d0["truong"] if t not in bo]})
    n = call("POST", "/hang-doi/them", json={"ids": [hid], "chi_chua_ai": True}).json()["da_xep"]
    check(n == 0, f"chỉ đổi cột khác -> không chạy lại ({n})")
    for path in (f"/ho-so/{hid}/xuat/xlsx", f"/xuat/xlsx?ids={hid}"):
        ws = load_workbook(io.BytesIO(call("GET", path).content)).active
        header = [c.value for c in ws[1]]
        rows = list(ws.iter_rows(min_row=2, values_only=True))
        empty = lambda name: all(not r[header.index(name)] for r in rows)  # noqa: E731
        check(len(header) == 23 and rows, f"{path}: 23 cột, {len(rows)} dòng")
        check(empty("Mã lưu trữ tài liệu") and empty("Ngôn ngữ") and empty("Thời hạn lưu trữ"),
              f"{path}: cột đã bỏ tick để trống")
        check(not empty("Số lượng trang") and not empty("Tên loại tài liệu"), f"{path}: cột còn tick vẫn có")
    csv_text = call("GET", f"/ho-so/{hid}/xuat/csv").content.decode("utf-8-sig")
    check("Tiếng Việt" not in csv_text, "CSV: cột Ngôn ngữ để trống")
    d1 = call("GET", f"/ho-so/{hid}").json()
    check(all(x["ngon_ngu"] for x in d1["tai_lieu"]), "dữ liệu trong app vẫn giữ (chỉ để trống khi xuất)")

finally:
    proc.terminate()
    proc.wait()

print("\nTẤT CẢ ĐẠT" if not failed else f"\n{failed} KIỂM TRA SAI")
sys.exit(1 if failed else 0)
