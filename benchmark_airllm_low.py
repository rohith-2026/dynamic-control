import os
import time
import threading
import psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["HF_HOME"] = os.path.abspath("models/airllm/cache")

import torch
from airllm import AutoModel

torch.set_num_threads(1)
torch.set_num_interop_threads(1)

MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
samples = []
stop = threading.Event()

def monitor():
    while not stop.is_set():
        samples.append({
            "cpu": psutil.cpu_percent(interval=0.5),
            "ram": psutil.virtual_memory().available / 1024**3,
            "process_ram": psutil.Process().memory_info().rss / 1024**3
        })

print("===== AIRLLM CPU BENCHMARK =====")
print("Model:", MODEL)
print("Device: CPU")
print("Threads: 1")
print("Compression: None")

worker = threading.Thread(target=monitor, daemon=True)
worker.start()

try:
    start = time.perf_counter()

    model = AutoModel.from_pretrained(
        MODEL,
        device="cpu",
        dtype=torch.float32,
        compression=None,
        max_seq_len=512,
        profiling_mode=False,
        prefetching=False,
        layer_shards_saving_path=os.path.abspath(
            "models/airllm/qwen2.5-0.5b"
        )
    )

    print(f"Load time: {time.perf_counter()-start:.2f}s")

    messages = [
        {"role": "system", "content": "You are JARVIS. Answer concisely."},
        {"role": "user", "content": "Explain cloud computing in two sentences."}
    ]

    prompt = model.tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = model.tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=384
    )

    start = time.perf_counter()

    with torch.inference_mode():
        output = model.generate(
            inputs["input_ids"],
            max_new_tokens=64,
            do_sample=False,
            use_cache=True
        )

    elapsed = time.perf_counter() - start

    sequences = output.sequences if hasattr(output, "sequences") else output
    generated = sequences[0][inputs["input_ids"].shape[-1]:]
    tokens = len(generated)

    print("\nResponse:")
    print(model.tokenizer.decode(
        generated,
        skip_special_tokens=True
    ))

    print(f"Generated tokens: {tokens}")
    print(f"Inference time: {elapsed:.2f}s")
    print(f"Tokens/sec: {tokens/elapsed:.2f}")

except Exception:
    import traceback
    traceback.print_exc()

finally:
    stop.set()
    worker.join()

    if samples:
        print("\n===== RESOURCE REPORT =====")
        print(f"Average CPU: {sum(s['cpu'] for s in samples)/len(samples):.2f}%")
        print(f"Peak CPU: {max(s['cpu'] for s in samples):.2f}%")
        print(f"Peak process RAM: {max(s['process_ram'] for s in samples):.2f} GiB")
        print(f"Minimum available RAM: {min(s['ram'] for s in samples):.2f} GiB")

    print("===== COMPLETE =====")

