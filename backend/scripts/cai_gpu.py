"""Cài PyTorch bản CUDA để phần đọc chữ (VietOCR) chạy trên card NVIDIA. Bộ cài (cai-dat.bat) tự gọi.

    python scripts/cai_gpu.py

- Máy không có card NVIDIA -> không làm gì.
- Đã có PyTorch bản CUDA -> không làm gì.
- Chọn bản CUDA hợp với driver (nvidia-smi cho biết driver hỗ trợ CUDA tới bản nào), thử lần lượt từ mới đến cũ.
- Cài xong mà card vẫn không dùng được (driver quá cũ...) -> app tự đọc chữ bằng CPU như trước, không hỏng gì.
"""

import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.hardware import detect, nvidia_cuda_version, torch_build  # noqa: E402

INDEX = "https://download.pytorch.org/whl/{}"
# Các bản CUDA PyTorch thường phát hành (mới -> cũ). Bản nào không có cho phiên bản torch đang dùng thì pip báo
# lỗi nhanh và thử bản tiếp theo.
CUDA_TAGS = [(13, 0), (12, 9), (12, 8), (12, 6), (12, 4)]


def base_version(pkg: str) -> str:
    return version(pkg).split("+")[0]


def cuda_works() -> bool:
    out = subprocess.run([sys.executable, "-c", "import torch; print(torch.cuda.is_available())"],
                         capture_output=True, text=True)
    return out.stdout.strip() == "True"


def main() -> int:
    hw = detect()
    nvidia = [g for g in hw.gpu if g.hang == "nvidia"]
    if not nvidia:
        print("Máy không có card NVIDIA -> đọc chữ bằng CPU (bỏ qua bước này).")
        return 0
    print(f"Có card {nvidia[0].ten}.")
    if torch_build() == "cuda":
        print("Đã có PyTorch bản dùng card NVIDIA, bỏ qua." + ("" if cuda_works() else
              " (Hiện chưa dùng được card — thử cập nhật driver NVIDIA; app vẫn chạy bằng CPU.)"))
        return 0
    try:
        torch_v, vision_v = base_version("torch"), base_version("torchvision")
    except PackageNotFoundError:
        print("Chưa cài PyTorch — chạy bước cài thư viện trước.")
        return 1
    drv = nvidia_cuda_version()
    tags = [t for t in CUDA_TAGS if drv is None or t <= drv]
    if not tags:
        print(f"Driver NVIDIA quá cũ (hỗ trợ CUDA {drv[0]}.{drv[1]}). Cập nhật driver rồi chạy lại cai-dat.bat. "
              "App vẫn chạy bằng CPU.")
        return 0
    for major, minor in tags:
        tag = f"cu{major}{minor}"
        print(f"Thử cài PyTorch {torch_v} bản CUDA {major}.{minor} (khoảng 2,5 GB)...")
        r = subprocess.run([sys.executable, "-m", "pip", "install", f"torch=={torch_v}+{tag}",
                            f"torchvision=={vision_v}+{tag}", "--index-url", INDEX.format(tag)])
        if r.returncode == 0:
            ok = cuda_works()
            print("[OK] Đọc chữ sẽ chạy trên card NVIDIA." if ok else
                  "[!] Đã cài nhưng chưa dùng được card (driver?). App vẫn đọc chữ bằng CPU.")
            return 0
    print("Không cài được PyTorch bản CUDA (không có bản phù hợp hoặc lỗi mạng). App vẫn đọc chữ bằng CPU.")
    return 0  # không chặn cài đặt: CPU vẫn chạy được


if __name__ == "__main__":
    raise SystemExit(main())
