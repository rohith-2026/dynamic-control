import argparse
import time
import statistics
import psutil
import openvino_genai as genai
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument(
    "--device",
    choices=["CPU", "GPU"],
    required=True
)
args = parser.parse_args()

MODEL = Path(__file__).resolve().parent / "models/qwen2.5-1.5b-int4"
DEVICE = args.device

PROMPT = (
    "Explain what cloud computing is, "
    "its benefits and three practical examples."
)

process = psutil.Process()

speeds = []
latencies = []
durations = []
memory_usage = []

print(f"\n========== {DEVICE} BENCHMARK ==========")
print(f"Available RAM: {psutil.virtual_memory().available / 1024**3:.2f} GB")

start = time.perf_counter()

pipe = genai.LLMPipeline(
    str(MODEL),
    DEVICE,
    PERFORMANCE_HINT="LATENCY",
    INFERENCE_PRECISION_HINT="f16" if DEVICE == "GPU" else "f32"
)

load_time = time.perf_counter() - start
print(f"Model load time: {load_time:.2f}s")

print("\nWarming up model...")

pipe.generate(
    ["Hello"],
    max_new_tokens=8,
    do_sample=False
)

for run in range(1, 4):

    start = time.perf_counter()

    # List input returns DecodedResults with performance metrics
    result = pipe.generate(
        [PROMPT],
        max_new_tokens=128,
        do_sample=False
    )

    elapsed = time.perf_counter() - start
    metrics = result.perf_metrics

    tokens = metrics.get_num_generated_tokens()
    speed = metrics.get_throughput().mean
    ttft = metrics.get_ttft().mean
    tpot = metrics.get_tpot().mean
    ram = process.memory_info().rss / 1024**2

    speeds.append(speed)
    latencies.append(ttft)
    durations.append(elapsed)
    memory_usage.append(ram)

    print(f"\n---------- RUN {run} ----------")
    print(f"Total response time: {elapsed:.2f}s")
    print(f"Generated tokens: {tokens}")
    print(f"Tokens/sec: {speed:.2f}")
    print(f"First token latency: {ttft:.2f} ms")
    print(f"Time per output token: {tpot:.2f} ms")
    print(f"Process RAM: {ram:.2f} MB")
    print(f"Available RAM: {psutil.virtual_memory().available / 1024**3:.2f} GB")
    print(f"Response: {result.texts[0]}")

print("\n========== FINAL SUMMARY ==========")
print(f"Device: {DEVICE}")
print(f"Model: Qwen2.5-1.5B-Instruct-INT4")
print(f"Model load time: {load_time:.2f}s")
print(f"Average tokens/sec: {statistics.mean(speeds):.2f}")
print(f"Maximum tokens/sec: {max(speeds):.2f}")
print(f"Average first token latency: {statistics.mean(latencies):.2f} ms")
print(f"Average response time: {statistics.mean(durations):.2f}s")
print(f"Average process RAM: {statistics.mean(memory_usage):.2f} MB")
print(f"Maximum sampled process RAM: {max(memory_usage):.2f} MB")
print("\n========== BENCHMARK COMPLETE ==========")

