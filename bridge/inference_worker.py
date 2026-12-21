"""One inference request in the existing inference environment; JSON-lines IPC."""
import json
import sys
from contextlib import redirect_stdout, contextmanager
import time

from bridge.runtime import ROOT
from extensions.engines.model_router import route
from extensions.security.execution import single_instance


def send(value):
    print(json.dumps(value, ensure_ascii=True), file=sys.__stdout__, flush=True)

@contextmanager
def local_guard():
    deadline=time.monotonic()+120
    while True:
        guard=single_instance(ROOT/'data'/'router.lock')
        try:
            guard.__enter__()
            break
        except RuntimeError:
            if time.monotonic()>=deadline:raise
            time.sleep(.2)
    try:yield
    finally:guard.__exit__(None,None,None)


def main():
    try:
        request = json.loads(sys.stdin.readline())
        with redirect_stdout(sys.stderr):
            answer = route(request['prompt'], request['mode'], request['tokens'], request['private'],
                           local_guard=local_guard,stream=True,
                           selected_model=request.get('selected_model'),
                           messages=request.get('messages'),
                           on_event=lambda event: send({'kind':'event','event':event}))
        send({'kind':'result','content':answer})
    except Exception as exc:
        # Never serialize provider errors, request bodies or credentials.
        send({'kind':'error','error':type(exc).__name__})
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
