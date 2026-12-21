import airllm
import inspect
import torch
import importlib.metadata
from pathlib import Path

print("===== AIRLLM ENVIRONMENT =====")
print("AirLLM:", importlib.metadata.version("airllm"))
print("PyTorch:", torch.__version__)
print("CUDA:", torch.cuda.is_available())
print("XPU:", hasattr(torch, "xpu") and torch.xpu.is_available())

root = Path(airllm.__file__).parent

keywords = [
    "device=",
    "compression=",
    "cuda",
    "bitsandbytes",
    "quantize_4bit",
    "dequantize_4bit",
    "compress_4bit",
    "device_map"
]

print("\n===== BACKEND CAPABILITIES =====")

for path in root.rglob("*.py"):
    lines = path.read_text(
        encoding="utf-8",
        errors="ignore"
    ).splitlines()

    matches = [
        (i, line.strip())
        for i, line in enumerate(lines, 1)
        if any(k in line.lower() for k in keywords)
    ]

    if matches:
        print(f"\n--- {path.relative_to(root)} ---")
        for number, line in matches[:40]:
            print(f"{number}: {line}")

print("\n===== COMPRESSION DEPENDENCIES =====")

for package in ["bitsandbytes", "accelerate", "transformers"]:
    try:
        print(package, importlib.metadata.version(package))
    except importlib.metadata.PackageNotFoundError:
        print(package, "NOT INSTALLED")
