"""Đọc chữ tiếng Việt bằng VietOCR (https://github.com/pbcquoc/vietocr, Apache-2.0).

Chạy hoàn toàn offline: config lấy từ app/vietocr_configs/ (bản sao từ repo VietOCR),
trọng số lấy từ models/vietocr/. Không gọi mạng để tải config hay trọng số ImageNet.

Máy có card NVIDIA và PyTorch bản CUDA (bộ cài tự cài, xem scripts/cai_gpu.py) -> đọc chữ trên GPU.
Không dùng được GPU (driver cũ, thiếu bộ nhớ...) -> tự quay về CPU. Ép chạy CPU: biến môi trường SOHOA_OCR_DEVICE=cpu.
"""

from __future__ import annotations

import os

import yaml
from PIL import Image

from app.config import VIETOCR_CONFIG_DIR, VIETOCR_MODELS, vietocr_weights_path


def pick_device() -> str:
    forced = os.environ.get("SOHOA_OCR_DEVICE", "").strip().lower()
    if forced in ("cpu", "cuda"):
        return forced
    try:
        import torch

        return "cuda" if torch.cuda.is_available() else "cpu"
    except Exception:  # noqa: BLE001
        return "cpu"


def load_vietocr_config(name: str, max_width: int, device: str = "cpu") -> dict:
    with open(VIETOCR_CONFIG_DIR / "base.yml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    with open(VIETOCR_CONFIG_DIR / VIETOCR_MODELS[name][0], encoding="utf-8") as f:
        cfg.update(yaml.safe_load(f))

    cfg["device"] = device
    cfg["weights"] = str(vietocr_weights_path(name))
    cfg["pretrain"] = None
    cfg["cnn"]["pretrained"] = False  # không tải trọng số ImageNet từ internet
    cfg["predictor"]["beamsearch"] = False
    # Dòng văn bản hành chính dài cả trang: mặc định 512px sẽ ép chữ quá hẹp.
    cfg["dataset"]["image_max_width"] = max_width
    return cfg


class VietOcrRecognizer:
    def __init__(self, name: str, max_width: int = 1600, threads: int | None = None):
        weights = vietocr_weights_path(name)
        if not weights.exists():
            raise FileNotFoundError(
                f"Chưa có trọng số VietOCR: {weights}. Chạy 'python scripts/download_models.py'."
            )

        import torch
        from vietocr.tool.config import Cfg
        from vietocr.tool.predictor import Predictor

        if threads:
            torch.set_num_threads(threads)
        self.name = name
        self.device = pick_device()
        if self.device == "cuda":
            try:
                self._predictor = Predictor(Cfg(load_vietocr_config(name, max_width, "cuda")))
                self._predictor.predict_batch([Image.new("RGB", (64, 32), "white")])  # thử chạy 1 lần
            except Exception:  # noqa: BLE001 — GPU không dùng được -> CPU
                self.device = "cpu"
        if self.device == "cpu":
            self._predictor = Predictor(Cfg(load_vietocr_config(name, max_width, "cpu")))

    def recognize(self, crops: list[Image.Image]) -> list[tuple[str, float]]:
        if not crops:
            return []
        texts, probs = self._predictor.predict_batch(crops, return_prob=True)
        return [(t, float(p)) for t, p in zip(texts, probs)]
