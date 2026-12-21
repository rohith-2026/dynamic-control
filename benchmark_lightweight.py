import json
import time
import threading
import urllib.request
import psutil

tests = {
    "jarvis-coder:latest":
        "Write a Python function to validate an IPv4 address.",
    "jarvis-reasoning:latest":
        "Explain how AWS private subnets access the internet securely."
}

for model, prompt in tests.items():
    samples = []
    stop = threading.Event()

    def monitor():
        while not stop.is_set():
            samples.append({
                "cpu": psutil.cpu_percent(interval=0.5),
                "ram": psutil.virtual_memory().available / 1024**3
            })

    print(f"\n===== {model} =====")
    print(f"Available RAM: {psutil.virtual_memory().available / 1024**3:.2f} GiB")

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "keep_alive": 0,
        "options": {
            "num_thread": 2,
            "num_ctx": 2048,
            "num_predict": 256,
            "num_gpu": 0
        }
    }

    request = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}
    )

    worker = threading.Thread(target=monitor, daemon=True)
    worker.start()
    start = time.perf_counter()

    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            result = json.load(response)

        duration = result.get("eval_duration", 0) / 1e9
        tokens = result.get("eval_count", 0)

        print("Response:", result.get("response", ""))
        print(f"Generated tokens: {tokens}")
        if duration:
            print(f"Tokens/sec: {tokens / duration:.2f}")
        print(f"Total time: {time.perf_counter() - start:.2f}s")

    except Exception as error:
        print(f"Error: {error}")

    finally:
        stop.set()
        worker.join()

    if samples:
        print(f"Average CPU: {sum(s['cpu'] for s in samples)/len(samples):.2f}%")
        print(f"Peak CPU: {max(s['cpu'] for s in samples):.2f}%")
        print(f"Minimum available RAM: {min(s['ram'] for s in samples):.2f} GiB")

    print("===== COMPLETE =====")
    time.sleep(3)
