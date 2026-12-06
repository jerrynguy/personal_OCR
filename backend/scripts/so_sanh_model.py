"""So sánh tốc độ + độ chính xác của các model AI trên CHÍNH các tài liệu đã làm trong app.

Lấy các tài liệu đã xử lý (ưu tiên tài liệu đã đánh dấu "đã soát" — giá trị đã được người kiểm tra là đáp án),
dùng lại kết quả đọc chữ đã lưu (không OCR lại), rồi cho từng model đọc lại phần AI và so với đáp án.
Không sửa gì trong CSDL.

    python scripts/so_sanh_model.py                     # mọi model trong danh mục đã có trên máy, tối đa 20 tài liệu
    python scripts/so_sanh_model.py --toi-da 50
    python scripts/so_sanh_model.py --model "D:\\models\\khac.gguf"   # thêm một model bất kỳ
    python scripts/so_sanh_model.py --ho-so 3 --ho-so 7  # chỉ lấy tài liệu của các hồ sơ này (id)

Kết quả: bảng trên màn hình + data/so_sanh/<giờ>.csv (từng tài liệu, từng trường).
"""

from __future__ import annotations

import argparse
import csv
import difflib
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import db  # noqa: E402
from app.config import DATA_DIR, LLM_CATALOG  # noqa: E402
from app.extract import extract_document  # noqa: E402
from app.llm import LlamaServer, catalog_model_path  # noqa: E402
from app.pipeline import load_ocr  # noqa: E402
from app.segment import Document  # noqa: E402

# Trường do AI đọc (luật đọc các trường còn lại -> giống nhau ở mọi model)
FIELDS = {
    "co_quan_ban_hanh": "Cơ quan",
    "trich_yeu_noi_dung": "Trích yếu",
    "tu_khoa": "Từ khóa",
    "nguoi_ky": "Người ký",
    "chuc_vu_nguoi_ky": "Chức vụ",
}


def norm(s) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[.;:,\"'()]", " ", str(s or ""))).strip().lower()


def similar(a, b) -> float:
    a, b = norm(a), norm(b)
    if not a and not b:
        return 1.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def pick_docs(ho_so_ids: list[int], limit: int) -> tuple[list[tuple[dict, dict, Document]], bool]:
    """[(hồ sơ, tài liệu đã lưu, Document dựng lại từ OCR đã lưu)]. Ưu tiên tài liệu đã soát."""
    ids = ho_so_ids or db.select_ids(trang_thai="xong")
    reviewed, others = [], []
    for hid in ids:
        info = db.load_ho_so(hid)
        for d in info["tai_lieu"]:
            a, _, b = str(d["trang_pdf"]).partition("-")
            nos = list(range(int(a), int(b or a) + 1))
            pages = [load_ocr(hid, n) for n in nos]
            if any(p is None for p in pages):
                continue
            item = (info["ho_so"], d, Document(pages, nos))
            (reviewed if d.get("da_soat") else others).append(item)
    if reviewed:
        return reviewed[:limit], True
    return others[:limit], False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, action="append", default=[], help="Thêm file .gguf để so sánh")
    parser.add_argument("--ho-so", type=int, action="append", default=[], help="Chỉ lấy hồ sơ có id này")
    parser.add_argument("--toi-da", type=int, default=20, help="Số tài liệu tối đa (mặc định 20)")
    args = parser.parse_args()

    models = [(m["ten"], catalog_model_path(k)) for k, m in LLM_CATALOG.items()]
    models = [(name, p) for name, p in models if p] + [(p.name, p) for p in args.model]
    if not models:
        print("Chưa có model nào trên máy. Bấm đúp cai-dat.bat hoặc tải ở trang Cài đặt của app.")
        return 1

    docs, has_truth = pick_docs(args.ho_so, args.toi_da)
    if not docs:
        print("Chưa có tài liệu nào đã xử lý xong (cần có kết quả đọc chữ). Hãy xử lý vài hồ sơ trong app trước.")
        return 1
    if has_truth:
        print(f"So với {len(docs)} tài liệu ĐÃ SOÁT (giá trị người kiểm tra đã xác nhận là đáp án).")
    else:
        print(f"Chưa có tài liệu nào đánh dấu 'đã soát' -> so với kết quả đang lưu của {len(docs)} tài liệu "
              "(tức là so giữa các model với nhau, không phải đáp án chuẩn).")

    rows, summary = [], []
    for name, path in models:
        print(f"\n=== {name}  ({path.name}, {path.stat().st_size / 1e9:.1f} GB)")
        server = LlamaServer(model_path=path)
        print(f"  Nạp model: {server.start():.1f}s  [{server.runtime['variant']}]")
        client = server.client()
        times, tokens, scores = [], [], {k: [] for k in FIELDS}
        exact = {k: 0 for k in FIELDS}
        try:
            for i, (ho_so, saved, doc) in enumerate(docs, 1):
                t0 = time.perf_counter()
                try:
                    rec = extract_document(doc, client, ho_so, stt=saved["stt"])
                except (ValueError, RuntimeError) as e:
                    print(f"  [{i}] LỖI: {str(e)[:150]}")
                    rec = {}
                dt = time.perf_counter() - t0
                if i > 1:  # tài liệu đầu còn phải đọc phần hướng dẫn (prompt) lần đầu -> không tính
                    times.append(dt)
                t = rec.get("_llm_timings") or {}
                tokens.append(t.get("predicted_n") or 0)
                for k in FIELDS:
                    sc = similar(rec.get(k, ""), saved.get(k, ""))
                    scores[k].append(sc)
                    exact[k] += norm(rec.get(k, "")) == norm(saved.get(k, ""))
                    rows.append([name, saved.get("ma_luu_tru_tai_lieu", ""), FIELDS[k], saved.get(k, ""),
                                 rec.get(k, ""), f"{sc:.2f}", f"{dt:.1f}"])
                print(f"  [{i}/{len(docs)}] {dt:5.1f}s  viết {t.get('predicted_n') or 0} token  "
                      f"{saved.get('ma_luu_tru_tai_lieu', '')}")
        finally:
            server.stop()
        avg = sum(times) / len(times) if times else 0.0
        summary.append((name, avg, sum(tokens) / max(len(tokens), 1),
                        {k: (sum(v) / len(v), exact[k] / len(v)) for k, v in scores.items()}))

    n = len(docs)
    print("\n" + "=" * 80)
    print(f"KẾT QUẢ ({n} tài liệu; giây/tài liệu không tính tài liệu đầu tiên)")
    for name, avg, tok, per in summary:
        overall = sum(s for s, _ in per.values()) / len(per)
        print(f"\n{name}\n  Tốc độ: {avg:.1f} giây/tài liệu, trung bình viết {tok:.0f} token")
        print(f"  Giống đáp án (trung bình): {overall:.0%}")
        for k, (sim, ex) in per.items():
            print(f"    {FIELDS[k]:10s} giống {sim:4.0%}   khớp hoàn toàn {ex:4.0%}")
    if len(summary) > 1:
        base = summary[-1] if summary[0][1] < summary[-1][1] else summary[0]
        fast = min(summary, key=lambda s: s[1])
        if fast is not base and fast[1] > 0:
            print(f"\n=> {fast[0]} nhanh gấp {base[1] / fast[1]:.1f} lần {base[0]}")

    out = DATA_DIR / "so_sanh" / f"{time.strftime('%Y%m%d_%H%M')}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Model", "Mã lưu trữ tài liệu", "Trường", "Đáp án", "Model đọc", "Giống", "Giây"])
        w.writerows(rows)
    print(f"\nChi tiết từng tài liệu: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
