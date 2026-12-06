"""Nhận diện phần cứng của máy đang chạy và chọn cách chạy LLM phù hợp.

App được cài trên nhiều loại máy (laptop văn phòng, workstation có card NVIDIA...) nên
KHÔNG được ghép cứng cấu hình theo một máy. Quy tắc:

- Card NVIDIA  -> llama.cpp bản CUDA, đưa model lên GPU (nhanh gấp nhiều lần CPU).
  Thiếu VRAM: chuyên gia (expert) của model MoE để ở RAM, phần còn lại lên GPU (--cpu-moe).
- Card AMD / Intel Arc rời -> bản Vulkan, đưa model lên GPU.
- Chỉ có GPU tích hợp (Intel Iris Xe, UHD...) -> bản CPU (tận dụng AVX2 / AVX-512).
- Model: mặc định model "nhanh" (~2,5 GB) chạy được trên mọi máy >= 8 GB RAM. Máy đủ RAM / VRAM thì gợi ý
  thêm bản "chính xác hơn" (người dùng tự chọn ở trang Cài đặt).
- Đọc chữ (VietOCR, PyTorch): card NVIDIA + PyTorch bản CUDA -> chạy trên GPU (xem app/vietocr_rec.py,
  scripts/cai_gpu.py). Phần tìm vùng chữ (PaddleOCR) vẫn chạy CPU: nhanh sẵn, bản GPU rất nặng và kén phiên bản.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass, field

@dataclass
class Gpu:
    ten: str
    hang: str  # nvidia | amd | intel | khac
    vram_gb: float | None  # None = không đọc được
    tich_hop: bool  # GPU tích hợp trong CPU (dùng chung RAM)


@dataclass
class Hardware:
    he_dieu_hanh: str
    cpu: str
    nhan: int
    luong: int
    ram_gb: float
    avx2: bool
    avx512: bool
    gpu: list[Gpu] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _run(cmd: list[str], timeout: int = 10) -> str:
    try:
        out = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        return out.stdout if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def _nvidia_gpus() -> list[Gpu]:
    if not shutil.which("nvidia-smi"):
        return []
    out = _run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"])
    gpus = []
    for line in out.strip().splitlines():
        name, _, mem = line.rpartition(",")
        try:
            gpus.append(Gpu(name.strip(), "nvidia", round(float(mem) / 1024, 1), False))
        except ValueError:
            continue
    return gpus


def _windows_gpus() -> list[Gpu]:
    """Card đồ họa theo Windows (dùng để biết hãng; VRAM của Windows không tin được > 4GB)."""
    out = _run([
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_VideoController | Select-Object Name | ConvertTo-Json",
    ], timeout=20)
    try:
        data = json.loads(out) if out.strip() else []
    except json.JSONDecodeError:
        return []
    if isinstance(data, dict):
        data = [data]
    gpus = []
    for d in data:
        name = (d.get("Name") or "").strip()
        low = name.lower()
        if not name or "microsoft basic" in low or "remote" in low:
            continue
        if "nvidia" in low:
            hang = "nvidia"
        elif "amd" in low or "radeon" in low:
            hang = "amd"
        elif "intel" in low:
            hang = "intel"
        else:
            hang = "khac"
        tich_hop = (hang == "intel" and "arc" not in low) or ("radeon" in low and "graphics" in low and "rx" not in low)
        gpus.append(Gpu(name, hang, None, tich_hop))
    return gpus


def detect() -> Hardware:
    import platform

    import psutil

    try:
        import cpuinfo

        info = cpuinfo.get_cpu_info()
        cpu_name, flags = info.get("brand_raw", ""), set(info.get("flags", []))
    except Exception:  # noqa: BLE001
        cpu_name, flags = platform.processor(), set()

    gpus = _nvidia_gpus()
    if sys.platform == "win32":
        known = {g.ten for g in gpus}
        gpus += [g for g in _windows_gpus() if g.ten not in known and not (g.hang == "nvidia" and gpus)]
    return Hardware(
        he_dieu_hanh=f"{platform.system()} {platform.release()}",
        cpu=cpu_name,
        nhan=psutil.cpu_count(logical=False) or 1,
        luong=psutil.cpu_count() or 1,
        ram_gb=round(psutil.virtual_memory().total / 2**30, 1),
        avx2="avx2" in flags,
        avx512="avx512f" in flags,
        gpu=gpus,
    )


def recommend(hw: Hardware) -> dict:
    """Cấu hình đề nghị cho llama.cpp, kèm lý do (để hiện cho người dùng). Số lớp lên GPU còn được chỉnh theo
    cỡ model cụ thể lúc chạy (fit_gpu)."""
    from app.config import LLM_CATALOG

    ly_do: list[str] = []
    nvidia = [g for g in hw.gpu if g.hang == "nvidia" and g.vram_gb]
    roi_khac = [g for g in hw.gpu if g.hang in ("amd", "intel") and not g.tich_hop]

    variant, gpu_layers = "cpu", 0
    vram = 0.0
    if nvidia:
        best = max(nvidia, key=lambda g: g.vram_gb)
        vram = best.vram_gb
        variant, gpu_layers = "cuda", 99
        ly_do.append(f"Có card NVIDIA {best.ten} ({vram:g} GB VRAM) -> chạy AI trên card đồ họa (CUDA)")
    elif roi_khac:
        variant, gpu_layers = "vulkan", 99
        ly_do.append(f"Có card rời {roi_khac[0].ten} -> chạy AI trên card đồ họa (Vulkan)")
    else:
        simd = "AVX-512" if hw.avx512 else "AVX2" if hw.avx2 else "không có AVX2 (sẽ chậm)"
        ly_do.append(f"Không có card đồ họa rời -> chạy AI trên CPU ({hw.nhan} nhân, {simd})")

    nhanh, chinh_xac = LLM_CATALOG["nhanh"], LLM_CATALOG["chinh_xac"]
    co_the_chinh_xac = hw.ram_gb >= chinh_xac["ram_toi_thieu"] or vram >= chinh_xac["dung_luong_gb"] + 1
    if hw.ram_gb < nhanh["ram_toi_thieu"]:
        ly_do.append(f"RAM {hw.ram_gb:g} GB là RẤT THẤP — AI có thể không chạy được; nên dùng máy >= 16 GB")
    elif co_the_chinh_xac:
        ly_do.append(f"Máy đủ mạnh để dùng cả model '{chinh_xac['ten']}' (chậm hơn, chính xác hơn) nếu muốn")

    return {
        "llama_variant": variant,
        "gpu_layers": gpu_layers,
        "extra_args": [],
        "vram_gb": vram,
        "co_nvidia": bool(nvidia),
        "model_ten": nhanh["ten"],
        "co_the_chinh_xac": co_the_chinh_xac,
        "ly_do": ly_do,
    }


def is_moe(model_name: str) -> bool:
    """Model MoE (nhiều 'chuyên gia'): thiếu VRAM thì để chuyên gia ở RAM (--cpu-moe) vẫn nhanh."""
    n = model_name.lower()
    return "gpt-oss" in n or "moe" in n or any(f"-a{k}b" in n for k in (3, 4, 22))


def fit_gpu(rec: dict, model_size_gb: float, model_name: str) -> tuple[int, list[str], str]:
    """(số lớp lên GPU, tham số thêm, ghi chú) cho một model cụ thể trên card NVIDIA đã dò (rec)."""
    gpu_layers, extra = rec["gpu_layers"], list(rec["extra_args"])
    vram = rec.get("vram_gb") or 0
    if rec["llama_variant"] != "cuda" or not vram or vram >= model_size_gb + 1:
        return gpu_layers, extra, ""
    if is_moe(model_name):  # MoE: chuyên gia ở RAM, phần còn lại trên GPU -> vẫn nhanh khi thiếu VRAM
        return gpu_layers, [*extra, "--cpu-moe"], f"VRAM {vram:g} GB chưa đủ chứa cả model -> để phần 'chuyên gia' ở RAM"
    return 0, extra, f"VRAM {vram:g} GB chưa đủ chứa model {model_size_gb:.1f} GB -> chạy AI trên CPU"


def torch_build() -> str:
    """PyTorch đang cài là bản 'cuda' (dùng được card NVIDIA), 'cpu', hay '' (chưa cài). Không import torch."""
    from importlib.metadata import PackageNotFoundError, version

    try:
        v = version("torch")
    except PackageNotFoundError:
        return ""
    return "cuda" if "+cu" in v else "cpu"


def nvidia_cuda_version() -> tuple[int, int] | None:
    """Bản CUDA cao nhất driver NVIDIA hỗ trợ (dòng 'CUDA Version: 12.8' của nvidia-smi)."""
    import re

    if not shutil.which("nvidia-smi"):
        return None
    m = re.search(r"CUDA Version:\s*(\d+)\.(\d+)", _run(["nvidia-smi"]))
    return (int(m.group(1)), int(m.group(2))) if m else None


def suggestions(rec: dict, installed_llama: list[str]) -> list[str]:
    """Việc nên làm để máy này chạy nhanh hơn (hiện ở trang Cài đặt / Kiểm tra máy)."""
    out = []
    if rec["llama_variant"] != "cpu" and rec["llama_variant"] not in installed_llama:
        out.append("Máy có card đồ họa nhưng phần AI chưa dùng được card. Bấm đúp cai-dat.bat (cần mạng) "
                   "để cài bản chạy trên card — nhanh hơn nhiều.")
    if rec.get("co_nvidia") and torch_build() == "cpu":
        out.append("Máy có card NVIDIA nhưng phần đọc chữ chưa dùng được card. Bấm đúp cai-dat.bat (cần mạng, "
                   "tải thêm khoảng 2,5 GB) để đọc chữ nhanh hơn.")
    return out
