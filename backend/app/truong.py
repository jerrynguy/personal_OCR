"""Trường người dùng chọn lấy từ nội dung văn bản ("gói trường").

Người dùng không cần mọi trường thì bỏ bớt cho nhanh: trường không chọn -> không đọc (không hỏi AI),
ẩn ở màn soát, cột tương ứng trong file Excel ĐỂ TRỐNG (file vẫn đủ 23 cột — người dùng chốt 2026-12).
Không chọn trường nào cần AI -> bỏ hẳn bước AI (chỉ vài giây mỗi trang).

Hai loại (người dùng chốt 2026-12: hiện đủ 23 cột, "chủ yếu xoay quanh 7 cột đọc từ văn bản"):
- TRUONG: 7 cột ĐỌC TỪ VĂN BẢN (6 nhóm) — tốn thời gian, bỏ bớt thì nhanh hơn. Có 3 gói chọn nhanh.
- COT_KHAC: 16 cột còn lại (lấy từ thông tin hồ sơ, app tự tính, nhập tay) — không tốn thời gian, mặc định
  TICK SẴN; bỏ tick thì cột đó để trống khi xuất (export.blank_off).
Cả hai lưu chung một danh sách id ở ho_so.truong (id cột khác = key trường trong tt05.json). NULL = tất cả.
"Người ký, chức vụ" không thuộc 23 cột của Thông tư -> từ 2026-12 không đọc nữa (không tốn AI).
"""

from __future__ import annotations

from app.tt05 import fields

# id nhóm: (nhãn hiện cho người dùng, các trường trong bản ghi, cần AI?)
TRUONG = {
    "ten_loai": ("Tên loại văn bản", ["ten_loai_tai_lieu"], False),
    "so_ky_hieu": ("Số và ký hiệu", ["so_cua_tai_lieu", "ky_hieu_cua_tai_lieu"], False),
    "ngay": ("Ngày ban hành", ["ngay_ban_hanh"], False),
    "co_quan": ("Cơ quan ban hành", ["co_quan_ban_hanh"], True),
    "trich_yeu": ("Trích yếu nội dung", ["trich_yeu_noi_dung"], True),
    "tu_khoa": ("Từ khóa", ["tu_khoa"], True),
}
ALL = list(TRUONG)
# Không thuộc 23 cột điểm c (chỉ là cột phụ để soát) -> không đọc, ẩn ở màn soát.
LUON_BO = {"nguoi_ky", "chuc_vu_nguoi_ky"}

# 16 cột còn lại của điểm c: nhóm hiện cho người dùng theo nguồn trong tt05.json
NHOM_COT = {"ke_thua_ho_so": "Lấy từ thông tin hồ sơ", "tu_tinh": "App tự điền", "llm": "App tự điền",
            "luat": "App tự điền", "nhap_tay": "Nhập tay (trống nếu không nhập)"}
_DOC = {k for v in TRUONG.values() for k in v[1]}
_THU_TU_NHOM = ["Lấy từ thông tin hồ sơ", "App tự điền", "Nhập tay (trống nếu không nhập)", "Khác"]
COT_KHAC = sorted(((f["key"], f["label"], NHOM_COT.get(f.get("nguon", ""), "Khác"))
                   for f in fields("tai_lieu") if f["key"] not in _DOC),
                  key=lambda c: _THU_TU_NHOM.index(c[2]))
COT_KHAC_IDS = [c[0] for c in COT_KHAC]

GOI = {
    "nhanh_nhat": {
        "ten": "Nhanh nhất",
        "mo_ta": "Tên loại, số, ký hiệu, ngày — không dùng AI, vài giây mỗi trang",
        "truong": ["ten_loai", "so_ky_hieu", "ngay"],
    },
    "co_ban": {
        "ten": "Cơ bản",
        "mo_ta": "Thêm cơ quan ban hành và trích yếu — AI chỉ đọc 2 trường",
        "truong": ["ten_loai", "so_ky_hieu", "ngay", "co_quan", "trich_yeu"],
    },
    "day_du": {
        "ten": "Đầy đủ",
        "mo_ta": "Thêm từ khóa — đủ cả 7 cột đọc từ văn bản",
        "truong": ALL,
    },
}


def normalize(truong) -> list[str]:
    """Danh sách id hợp lệ, đúng thứ tự (7 cột đọc từ văn bản trước, rồi cột khác).
    None / rỗng / không có trường đọc từ văn bản nào -> tất cả (hồ sơ tạo trước khi có tính năng này)."""
    if not truong:
        return ALL + COT_KHAC_IDS
    s = set(truong)
    chosen = [t for t in ALL if t in s]
    if not chosen:
        return ALL + COT_KHAC_IDS
    return chosen + [c for c in COT_KHAC_IDS if c in s]


def doc_groups(truong) -> list[str]:
    """Các nhóm đọc từ văn bản đang chọn."""
    return [t for t in normalize(truong) if t in TRUONG]


def off_columns(truong) -> set[str]:
    """Các cột (key trong 23 cột điểm c) để TRỐNG khi xuất."""
    chosen = set(normalize(truong))
    return {c for c in COT_KHAC_IDS if c not in chosen} | skipped_keys(truong) - LUON_BO


def record_keys(truong) -> set[str]:
    """Các trường trong bản ghi tài liệu được lấy."""
    return {k for t in doc_groups(truong) for k in TRUONG[t][1]}


def skipped_keys(truong) -> set[str]:
    """Các trường KHÔNG lấy (để trống)."""
    return (_DOC - record_keys(truong)) | LUON_BO


def ai_groups(truong) -> list[str]:
    return [t for t in doc_groups(truong) if TRUONG[t][2]]


def needs_ai(truong) -> bool:
    return bool(ai_groups(truong))


def doc_ai_done(rec: dict, truong) -> bool:
    """AI đã đọc xong văn bản này cho đủ các trường đang chọn chưa? (chọn thêm trường sau khi đã chạy
    -> văn bản cần chạy AI lại cho trường mới)."""
    if not needs_ai(truong):
        return True
    if rec.get("ai_trang_thai") != "xong":
        return False
    done = rec.get("ai_truong")
    if done is None:  # xử lý trước khi có tính năng chọn trường: AI đã đọc đủ mọi trường
        return True
    return set(ai_groups(truong)) <= set(done)


def info() -> dict:
    """Cho giao diện: danh sách trường + các gói."""
    return {
        "truong": [{"id": t, "ten": v[0], "can_ai": v[2], "khoa": v[1]} for t, v in TRUONG.items()],
        "goi": [{"id": g, **v} for g, v in GOI.items()],
        "cot_khac": [{"id": k, "ten": ten, "nhom": nhom} for k, ten, nhom in COT_KHAC],
        "mac_dinh": "day_du",
    }
