"""Execution controls are independent of model output."""
from contextlib import contextmanager
from dataclasses import dataclass, field
import os
import re
from pathlib import Path
import threading
import time


def automatic_access(policy):
    return policy['access']=='full' and policy['mode'] in ('adaptive','drive')


GIT_WRITES={'git_commit','git_push','ankit_git_commit','ankit_git_push'}
COMMAND_TOOLS={'shell_exec','docker_shell_exec','ankit_shell_run','ankit_project_launch',
               'code_interpreter','code_interpreter_docker','repl'}


def git_write(command):
    """Recognize literal Git writes in shell chains, quoted executables and argv."""
    if isinstance(command,(list,tuple)):command=' '.join(map(str,command))
    if not isinstance(command,str):return False
    # Python subprocess lists and PowerShell's quoted executable syntax.
    command=re.sub(r"""['"]\s*,\s*['"]""",' ',command)
    command=re.sub(r"""['"\x60^]""",'',command)
    for match in re.finditer(r'(?i)(?<![\w.-])git(?:\.exe)?(?:-|\s+)',command):
        tail=command[match.end():].lstrip()
        if re.match(r'(?i)(push|commit)\b',tail):return True
        if tail.startswith('-'):
            # Global options such as -C and --git-dir can include spaces.
            segment=re.split(r'[;&|\r\n]',tail,1)[0]
            if re.search(r'(?i)\s(?:push|commit)\b',segment):return True
    return False


def needs_git_approval(name,args):
    if name in GIT_WRITES:return True
    if name.startswith('ankit_ui_'):
        return git_write(args.get('text')) or git_write(args.get('keys'))
    return any(git_write(args.get(key)) for key in ('command','cmd','script','code','argv'))


class Cancelled(RuntimeError):
    pass


class BudgetExceeded(RuntimeError):
    pass


@dataclass
class Execution:
    timeout: float = 180
    max_tool_calls: int = 8
    cancelled: threading.Event = field(default_factory=threading.Event)
    started: float = field(default_factory=time.monotonic)
    tool_calls: int = 0
    lock: threading.Lock = field(default_factory=threading.Lock)

    def check(self):
        if self.cancelled.is_set():
            raise Cancelled('Task cancelled')
        if time.monotonic() - self.started >= self.timeout:
            raise BudgetExceeded('Task time budget exceeded')

    permission: object = None
    private: bool = True
    delegated: bool = False
    automatic: bool = False
    selected_model: str | None = None
    read_grants: set = field(default_factory=set)

    def tool(self,name=None):
        with self.lock:
            self.check()
            if self.permission and not self.permission(name):
                raise PermissionError('Skill unavailable under current policy')
            if self.tool_calls >= self.max_tool_calls:
                raise BudgetExceeded('Tool budget exceeded')
            self.tool_calls += 1


@contextmanager
def single_instance(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a+b') as handle:
        if handle.tell() == 0:
            handle.write(b'0')
            handle.flush()
        handle.seek(0)
        if os.name == 'nt':
            import msvcrt
            try:
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise RuntimeError('Another JARVIS operation holds the runtime lock') from None
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == 'nt':
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle, fcntl.LOCK_UN)
