"""Trường người dùng chọn lấy từ nội dung văn bản ("gói trường").

Người dùng không cần mọi trường thì bỏ bớt cho nhanh: trường không chọn -> không đọc (không hỏi AI),
ẩn ở màn soát, cột tương ứng trong file Excel ĐỂ TRỐNG (file vẫn đủ 23 cột — người dùng chốt 2026-12).
Không chọn trường nào cần AI -> bỏ hẳn bước AI (chỉ vài giây mỗi trang).

Chỉ các trường ĐỌC TỪ VĂN BẢN mới chọn được. Các trường lấy từ thông tin hồ sơ (thời hạn, mức độ tiếp cận...)
hoặc tự tính (mã lưu trữ, số trang...) không tốn thời gian nên luôn có.
"""

from __future__ import annotations

# id nhóm: (nhãn hiện cho người dùng, các trường trong bản ghi, cần AI?)
TRUONG = {
    "ten_loai": ("Tên loại văn bản", ["ten_loai_tai_lieu"], False),
    "so_ky_hieu": ("Số và ký hiệu", ["so_cua_tai_lieu", "ky_hieu_cua_tai_lieu"], False),
    "ngay": ("Ngày ban hành", ["ngay_ban_hanh"], False),
    "co_quan": ("Cơ quan ban hành", ["co_quan_ban_hanh"], True),
    "trich_yeu": ("Trích yếu nội dung", ["trich_yeu_noi_dung"], True),
    "tu_khoa": ("Từ khóa", ["tu_khoa"], True),
    "nguoi_ky": ("Người ký, chức vụ", ["nguoi_ky", "chuc_vu_nguoi_ky"], True),
}
ALL = list(TRUONG)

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
        "mo_ta": "Thêm từ khóa, người ký, chức vụ",
        "truong": ALL,
    },
}


def normalize(truong) -> list[str]:
    """Danh sách id hợp lệ, đúng thứ tự. None / rỗng / sai -> đầy đủ (hồ sơ tạo trước khi có tính năng này)."""
    if not truong:
        return list(ALL)
    chosen = [t for t in ALL if t in set(truong)]
    return chosen or list(ALL)


def record_keys(truong) -> set[str]:
    """Các trường trong bản ghi tài liệu được lấy."""
    return {k for t in normalize(truong) for k in TRUONG[t][1]}


def skipped_keys(truong) -> set[str]:
    """Các trường KHÔNG lấy (để trống)."""
    return {k for t in ALL for k in TRUONG[t][1]} - record_keys(truong)


def ai_groups(truong) -> list[str]:
    return [t for t in normalize(truong) if TRUONG[t][2]]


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
        "mac_dinh": "day_du",
    }
