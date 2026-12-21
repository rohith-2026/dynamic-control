"""One opt-in Freefall overlay per backend. No idle screen capture."""
import json
import subprocess
import threading

from bridge import rust_engine


class Freefall:
    def __init__(self, emergency):
        self.emergency = emergency
        self.lock = threading.RLock()
        self.child = None
        self.target = None
        self.ready = threading.Event()

    @property
    def active(self):
        with self.lock:
            return self.ready.is_set() and self.child is not None and self.child.poll() is None

    def start(self):
        with self.lock:
            if self.active:
                return
            if not rust_engine.available():
                raise RuntimeError('Freefall helper unavailable')
            if self.child is None or self.child.poll() is not None:
                self.ready.clear()
                self.target = None
                self.child = subprocess.Popen([str(rust_engine.binary_path()), '--island'],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                    text=True, encoding='utf-8', creationflags=subprocess.CREATE_NO_WINDOW)
                threading.Thread(target=self._listen,args=(self.child,),daemon=True).start()
        if not self.ready.wait(3) or not self.active:
            self.stop()
            raise RuntimeError('Freefall overlay did not start')

    def _listen(self, child):
        with child.stdout:
            for line in child.stdout:
                with self.lock:
                    if self.child is not child:
                        return
                    if line.strip() == 'ready':
                        self.ready.set()
                    elif line.startswith('target '):
                        _, hwnd, pid = line.split()
                        self.target = (int(hwnd),int(pid))
                    elif line.strip() == 'clear':
                        self.target = None
                    elif line.strip() == 'stop':
                        break
            else:
                return
        self.emergency()

    def show(self, label, box=None):
        with self.lock:
            if not self.active:
                return
            point = [(box[0]+box[2])//2,(box[1]+box[3])//2] if box else None
            try:
                self.child.stdin.write(json.dumps([label,point])+'\n')
                self.child.stdin.flush()
            except OSError:
                self.ready.clear()

    def stop(self):
        with self.lock:
            child,self.child = self.child,None
            self.ready.clear()
            self.target = None
        if child:
            try:
                child.stdin.close()
            except OSError:
                pass
            try:
                child.wait(timeout=1)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait(timeout=2)

