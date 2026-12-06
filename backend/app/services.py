"""Giữ OCR và LLM trong bộ nhớ để dùng lại giữa các lần xử lý.

- OCR (~1–2 GB RAM): nạp lần đầu cần dùng, giữ đến khi tắt app.
- LLM (3–14 GB RAM tùy model): bật llama-server khi cần; tự TẮT sau LLM_IDLE_SECONDS không dùng
  để trả RAM cho máy.
- warm_up(): nạp sẵn cả hai ngay khi mở app (luồng nền) để lúc bấm "Xử lý" không phải chờ.
"""

from __future__ import annotations

import threading
import time

from app.llm import LlamaServer, LlmClient

LLM_IDLE_SECONDS = 1800  # 30 phút không dùng thì tắt LLM để trả RAM


class OcrService:
    def __init__(self, factory=None):
        self._factory = factory
        self._engine = None
        self._lock = threading.Lock()

    def get(self):
        with self._lock:
            if self._engine is None:
                if self._factory is None:
                    from app.ocr import OcrEngine

                    self._factory = OcrEngine
                self._engine = self._factory()
            return self._engine

    @property
    def loaded(self) -> bool:
        return self._engine is not None


class LlmService:
    def __init__(self, idle_seconds: int = LLM_IDLE_SECONDS):
        self.idle_seconds = idle_seconds
        self._server: LlamaServer | None = None
        self._lock = threading.Lock()
        self._last_used = 0.0
        self.loading = False  # đang nạp model
        self.last_error = ""  # lỗi lần nạp gần nhất (hiện trên giao diện)
        self._watcher = threading.Thread(target=self._idle_loop, daemon=True)
        self._watcher.start()

    def client(self) -> LlmClient:
        with self._lock:
            if self._server is None or self._server.proc is None or self._server.proc.poll() is not None:
                self.loading = True
                try:
                    server = LlamaServer()
                    server.start()
                except Exception as e:
                    self.last_error = str(e)
                    raise
                finally:
                    self.loading = False
                self._server = server
                self.last_error = ""
            self._last_used = time.monotonic()
            return self._server.client()

    @property
    def model_name(self) -> str:
        return self._server.model_path.name if self._server else ""

    def switch_model(self, path, on_done=None) -> None:
        """Đổi model: tắt model cũ, nạp thử model mới ở nền. Nạp lỗi -> quay về model cũ."""
        from app.llm import _llm_config, active_model_path, set_active_model

        try:
            previous = active_model_path()
        except FileNotFoundError:
            previous = None
        prev_tu_chon = bool(_llm_config().get("tu_chon"))
        set_active_model(path, tu_chon=True)
        self.stop()
        self.loading, self.last_error = True, ""

        def run():
            try:
                self.client()
            except Exception as e:  # noqa: BLE001
                msg = f"Không nạp được model {path.name}: {e}"
                if previous and previous != path:
                    set_active_model(previous, tu_chon=prev_tu_chon)
                    msg += f" — đã quay về model cũ ({previous.name})"
                self.last_error = msg
            finally:
                self.loading = False
                if on_done:
                    on_done()

        threading.Thread(target=run, daemon=True, name="llm-switch").start()

    def touch(self) -> None:
        self._last_used = time.monotonic()

    def stop(self) -> None:
        with self._lock:
            if self._server is not None:
                self._server.stop()
                self._server = None

    @property
    def running(self) -> bool:
        return self._server is not None and self._server.proc is not None and self._server.proc.poll() is None

    def _idle_loop(self) -> None:
        while True:
            time.sleep(15)
            if self.running and time.monotonic() - self._last_used > self.idle_seconds:
                self.stop()


def warm_up(ocr: OcrService, llm: LlmService, log=print) -> None:
    """Nạp sẵn OCR rồi LLM ở luồng nền. Lỗi (thiếu model...) chỉ ghi log, không làm hỏng app."""

    def run():
        import time as _t

        for name, fn in (("OCR", ocr.get), ("LLM", llm.client)):
            t0 = _t.perf_counter()
            try:
                fn()
                log(f"Đã nạp sẵn {name}: {_t.perf_counter() - t0:.1f}s")
            except Exception as e:  # noqa: BLE001
                log(f"Không nạp sẵn được {name}: {e}")

    threading.Thread(target=run, daemon=True, name="warm-up").start()
