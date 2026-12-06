"""Xuất dữ liệu TÀI LIỆU (Điều 4 khoản 1 điểm c TT 05/2025/TT-BNV) ra Excel / CSV,
và tách PDF hồ sơ thành từng tệp tài liệu.

File xuất CHỈ gồm 23 cột của điểm c, đúng thứ tự và tên trong Thông tư; mỗi văn bản một dòng.
Xuất nhiều hồ sơ vào 1 file: các dòng nối tiếp nhau theo hồ sơ (cột 'Mã lưu trữ tài liệu' đã gồm mã hồ sơ).
(Thông tin phông / hồ sơ và các cột phụ để soát chỉ dùng trong app, không xuất ra.)
"""

from __future__ import annotations

import csv
from pathlib import Path

import pymupdf
from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from app.sources import split_to_files
from app.truong import off_columns
from app.tt05 import fields

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
WIDE = {"trich_yeu_noi_dung": 50, "co_quan_ban_hanh": 32, "tu_khoa": 30, "ghi_chu": 25, "ma_luu_tru_tai_lieu": 22}


def columns() -> list[tuple[str, str]]:
    """[(key, tên cột theo Thông tư)] — đúng 23 trường điểm c, đúng thứ tự."""
    return [(f["key"], f["label"]) for f in fields("tai_lieu")]


def blank_off(docs, truong):
    """Cột người dùng bỏ tick (app/truong.py) -> để trống trong file xuất (file vẫn đủ 23 cột)."""
    off = off_columns(truong)
    for d in docs:
        yield {**d, **{k: "" for k in off}} if off else d


def rows(docs: list[dict]) -> list[list]:
    cols = columns()
    return [[d.get(k, "") for k, _ in cols] for d in docs]


def write_xlsx(docs, path: Path) -> Path:
    """Ghi các tài liệu (iterable, có thể của nhiều hồ sơ) ra 1 file Excel 23 cột.

    Chế độ write_only: xuất được hàng chục nghìn dòng mà không tốn nhiều RAM (~8 giây / 30.000 dòng)."""
    wb = Workbook(write_only=True)
    ws = wb.create_sheet("Tài liệu")
    cols = columns()
    for c, (key, _label) in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(c)].width = WIDE.get(key, 16)
    ws.freeze_panes = "A2"
    header = []
    for _key, label in cols:
        cell = WriteOnlyCell(ws, value=label)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = BORDER
        header.append(cell)
    ws.row_dimensions[1].height = 60
    ws.append(header)
    n = 0
    for d in docs:
        row = []
        for k, _ in cols:
            cell = WriteOnlyCell(ws, value=d.get(k, ""))
            cell.border, cell.alignment = BORDER, WRAP
            row.append(cell)
        ws.append(row)
        n += 1
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{max(n + 1, 1)}"
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path


def export_xlsx(result: dict, path: Path) -> Path:
    return write_xlsx(blank_off(result["tai_lieu"], result.get("truong")), path)


def export_csv(result: dict, path: Path) -> Path:
    """Một file CSV, mã hóa UTF-8 có BOM để Excel mở đúng tiếng Việt."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([label for _k, label in columns()])
        w.writerows(rows(blank_off(result["tai_lieu"], result.get("truong"))))
    return path


def split_pdf(pdf_path: Path, docs: list[dict], out_dir: Path) -> list[Path]:
    """Tách 1 file PDF hồ sơ thành từng tệp tài liệu (tên tệp = cột 'Tệp tin tài liệu')."""
    with pymupdf.open(pdf_path) as d:
        n = d.page_count
    return split_to_files([{"duong_dan": str(pdf_path), "ten": pdf_path.name, "so_trang": n, "trang_dau": 1}],
                          docs, out_dir)
