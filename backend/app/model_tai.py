"""Tải model AI trong danh mục ngay từ app (trang Cài đặt), chạy nền, có tiến độ.

Dùng khi: máy cài bản cũ muốn chuyển sang model nhanh, hoặc muốn thử bản "chính xác hơn".
App chỉ kết nối mạng khi người dùng BẤM tải; tài liệu không bao giờ được gửi đi.
"""

from __future__ import annotations

import threading


class ModelDownloads:
    def __init__(self, on_done=None):
        self._lock = threading.Lock()
        self._state: dict | None = None  # {goi, da_tai, tong, xong, loi, dang_chay}
        self._stop = False
        self._on_done = on_done  # on_done(goi, path) sau khi tải xong

    def start(self, key: str) -> dict:
        with self._lock:
            if self._state and self._state["dang_chay"]:
                raise RuntimeError("Đang tải một model khác — chờ xong hoặc bấm Dừng")
            self._state = {"goi": key, "da_tai": 0, "tong": None, "xong": False, "loi": "", "dang_chay": True}
            self._stop = False
        threading.Thread(target=self._run, args=(key,), daemon=True, name="tai-model").start()
        return self.status()

    def _run(self, key: str) -> None:
        from app.download import DownloadError, fetch_catalog_model

        def progress(have, size):
            self._state.update(da_tai=have, tong=size)

        try:
            path = fetch_catalog_model(key, log=lambda *a, **k: None, progress=progress,
                                       cancelled=lambda: self._stop)
            self._state.update(xong=True, da_tai=path.stat().st_size, tong=path.stat().st_size)
            if self._on_done:
                self._on_done(key, path)
        except DownloadError as e:
            self._state["loi"] = str(e)
        except Exception as e:  # noqa: BLE001
            self._state["loi"] = f"Lỗi khi tải: {e}"
        finally:
            self._state["dang_chay"] = False

    def cancel(self) -> None:
        self._stop = True

    def status(self) -> dict | None:
        return dict(self._state) if self._state else None
