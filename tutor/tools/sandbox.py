"""Task 1: the sandbox. A safe place to run a student's code, in Python or C++.

Every program we run is a stdin -> stdout program, like on Codeforces or LeetCode's
"custom input": it reads its input from standard input and prints its answer.

You write four functions in this file:
    check_syntax(code, language)        does the code even compile? which line is wrong?
    classify(returncode, stderr, ...)   what happened, as one verdict word
    run_code(code, language, input)     run it with limits, return a RunResult
    verify_repair(original, repaired, flagged_lines, language)
                                        did a syntax repair change ONLY the flagged lines?

Everything else in this file is given: the limits, the Python guard and the C++ compile step.
Read them, because the notes ask you about them.

Verdicts (the same words online judges use):
    "OK"   finished normally (exit code 0). It does NOT mean the answer is right.
    "CE"   Compile Error: a syntax problem, the program never started
    "TLE"  Time Limit Exceeded: we had to stop it
    "RE"   Runtime Error: it crashed (exception, sanitizer report, non-zero exit code)
    "MLE"  Memory Limit Exceeded
    "OLE"  Output Limit Exceeded: it printed too much
"""
from __future__ import annotations

import difflib
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass

try:
    import resource  # Linux / macOS only. On Windows, use WSL (see setup/setup_guide.md).
except ImportError:  # pragma: no cover
    resource = None

LANGUAGES = ("python", "cpp")


@dataclass
class RunResult:
    verdict: str            # "OK", "CE", "TLE", "RE", "MLE" or "OLE"
    stdout: str
    stderr: str             # error text: a traceback, a compiler message or a sanitizer report
    returncode: int | None  # None if it never ran (CE) or we stopped it (TLE)
    seconds: float          # wall-clock time of the run (compiling is not counted)

    @property
    def ok(self) -> bool:
        return self.verdict == "OK"


@dataclass
class SyntaxIssue:
    line: int               # 1-based line number in the student's code
    message: str            # the compiler's own words, e.g. "expected ':'"


# ----------------------------------------------------------------------------
# Given: the pieces that keep the computer safe
# ----------------------------------------------------------------------------
GUARD = '''\
import runpy, sys
BLOCKED = ("socket.", "subprocess.", "os.system", "os.exec", "os.fork", "os.posix_spawn",
           "os.spawn", "ctypes.", "shutil.rmtree")
def guard(event, args):
    if event.startswith(BLOCKED):
        raise PermissionError("blocked by the sandbox: " + event)
sys.addaudithook(guard)
runpy.run_path(sys.argv[1], run_name="__main__")
'''

CPP_FLAGS = ["-std=c++17", "-O1", "-g", "-fsanitize=address,undefined",
             "-fno-sanitize-recover=all", "-D_GLIBCXX_DEBUG"]
CPP_COMPILER = os.environ.get("CXX", "g++")


def cpp_available() -> bool:
    return shutil.which(CPP_COMPILER) is not None


_COMPILE_CACHE = os.path.join(tempfile.gettempdir(), "dsa_tutor_cpp_cache")


def compile_cpp(code: str, folder: str) -> tuple[str | None, str]:
    """Compile `code` into a program. Given.
    Returns (path_to_program, "") on success, or (None, compiler_messages) on failure."""
    import hashlib
    key = hashlib.sha256((" ".join([CPP_COMPILER, *CPP_FLAGS]) + "\n" + code).encode()).hexdigest()[:16]
    cache = os.path.join(_COMPILE_CACHE, key)
    exe = os.path.join(cache, "main")
    if os.path.exists(exe):
        return exe, ""
    os.makedirs(cache, exist_ok=True)
    src = os.path.join(folder, "main.cpp")
    with open(src, "w", encoding="utf-8") as f:
        f.write(code)
    tmp_exe = os.path.join(folder, "main")
    p = subprocess.run([CPP_COMPILER, *CPP_FLAGS, src, "-o", tmp_exe],
                       capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        return None, p.stderr
    shutil.copy2(tmp_exe, exe + ".part")
    os.replace(exe + ".part", exe)
    return exe, ""


def _limit_resources(memory_mb: int | None, output_mb: int, cpu_seconds: int):
    """Runs inside the child process just before it starts the program (preexec_fn). Given."""
    os.setsid()
    if memory_mb is not None:
        mem = memory_mb * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
    out = output_mb * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_FSIZE, (out, out))
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))


def _run_with_limits(cmd: list[str], input_text: str, folder: str, time_limit: float,
                     memory_mb: int | None, output_mb: int):
    """Run a command with all the limits. Given.
    Returns (returncode, stdout, stderr, timed_out, seconds)."""
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONIOENCODING": "utf-8",
           "ASAN_OPTIONS": "detect_leaks=0:handle_abort=1"}
    out_path = os.path.join(folder, "stdout.txt")
    preexec = None
    if resource is not None:
        preexec = lambda: _limit_resources(memory_mb, output_mb, int(time_limit) + 1)  # noqa: E731
    timed_out = False
    start = time.perf_counter()
    with open(out_path, "w", encoding="utf-8") as out_file:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=out_file, stderr=subprocess.PIPE,
                             text=True, cwd=folder, env=env, preexec_fn=preexec)
        try:
            _, err = p.communicate(input_text, timeout=time_limit)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, AttributeError, PermissionError):
                p.kill()
            _, err = p.communicate()
    seconds = time.perf_counter() - start
    with open(out_path, encoding="utf-8", errors="replace") as f:
        out = f.read()
    return (None if timed_out else p.returncode), out, (err or ""), timed_out, seconds


# ----------------------------------------------------------------------------
# You write: check_syntax
# ----------------------------------------------------------------------------
_GPP_ERR = re.compile(r"^<stdin>:(\d+):\d+:\s*error:\s*(.+)$")


def check_syntax(code: str, language: str = "python") -> list[SyntaxIssue]:
    lang = language.lower()
    if lang == "python":
        try:
            compile(code, "main.py", "exec")
            return []
        except SyntaxError as e:
            return [SyntaxIssue(e.lineno or 1, e.msg or "syntax error")]

    if lang in ("cpp", "c++"):
        try:
            p = subprocess.run(
                [CPP_COMPILER, "-std=c++17", "-fsyntax-only", "-x", "c++", "-"],
                input=code, text=True, capture_output=True, timeout=15,
            )
        except FileNotFoundError:
            return [SyntaxIssue(1, f"{CPP_COMPILER} not found")]
        if p.returncode == 0:
            return []
        issues = []
        for line in p.stderr.splitlines():
            m = _GPP_ERR.match(line.strip())
            if m:
                issues.append(SyntaxIssue(int(m.group(1)), m.group(2).strip()))
        return issues or [SyntaxIssue(1, p.stderr.strip() or "compile error")]

    raise ValueError(f"unsupported language: {language}")


# ----------------------------------------------------------------------------
# You write: classify
# ----------------------------------------------------------------------------
def _sig(name: str) -> int | None:
    return getattr(signal, name, None) if hasattr(signal, name) else None


def classify(returncode: int | None, stderr: str, timed_out: bool) -> str:
    if timed_out:
        return "TLE"
    if returncode == 0:
        return "OK"
    if "MemoryError" in stderr:
        return "MLE"

    sig_xfsz = _sig("SIGXFSZ")
    sig_xcpu = _sig("SIGXCPU")
    sig_kill = _sig("SIGKILL")

    if "File too large" in stderr or (sig_xfsz is not None and returncode == -sig_xfsz):
        return "OLE"
    if sig_xcpu is not None and returncode == -sig_xcpu:
        return "TLE"
    if sig_kill is not None and returncode == -sig_kill:
        return "MLE"
    return "RE"


# ----------------------------------------------------------------------------
# You write: run_code
# ----------------------------------------------------------------------------
def run_code(code: str, language: str = "python", input_text: str = "", time_limit: float = 2.0,
             memory_mb: int = 256, output_mb: int = 1) -> RunResult:
    lang = language.lower()
    with tempfile.TemporaryDirectory() as folder:
        if lang == "python":
            issues = check_syntax(code, "python")
            if issues:
                msg = "; ".join(f"line {i.line}: {i.message}" for i in issues)
                return RunResult("CE", "", msg, None, 0.0)
            main_py = os.path.join(folder, "main.py")
            guard_py = os.path.join(folder, "guard.py")
            with open(main_py, "w", encoding="utf-8") as f:
                f.write(code)
            with open(guard_py, "w", encoding="utf-8") as f:
                f.write(GUARD)
            cmd = [sys.executable, "-I", guard_py, main_py]
            mem_limit = memory_mb
        elif lang in ("cpp", "c++"):
            exe, err = compile_cpp(code, folder)
            if exe is None:
                return RunResult("CE", "", err[-4000:], None, 0.0)
            cmd = [exe]
            mem_limit = None
        else:
            raise ValueError(f"unsupported language: {language}")

        rc, out, err, timed_out, seconds = _run_with_limits(
            cmd, input_text, folder, time_limit, mem_limit, output_mb
        )
        return RunResult(classify(rc, err, timed_out), out, err[-4000:], rc, seconds)


def run_python(code: str, stdin: str = "", time_limit: float = 2.0, memory_mb: int = 256,
               output_mb: int = 1) -> RunResult:
    """Shortcut used by the other tools: run_code(code, "python", ...). Given."""
    return run_code(code, "python", stdin, time_limit, memory_mb, output_mb)


# ----------------------------------------------------------------------------
# Optional (no marks), you may write: verify_repair
# ----------------------------------------------------------------------------
def changed_lines(original: str, repaired: str) -> set[int]:
    """1-based line numbers of the ORIGINAL code that the repair changed or deleted. Given."""
    a, b = original.splitlines(), repaired.splitlines()
    out = set()
    for tag, i1, i2, _, _ in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag in ("replace", "delete"):
            out.update(range(i1 + 1, i2 + 1))
        elif tag == "insert":
            out.add(max(i1, 1))
    return out


def verify_repair(original: str, repaired: str, flagged_lines: list[int],
                  language: str = "python") -> tuple[bool, str]:
    allowed = set(flagged_lines)
    bad = sorted(changed_lines(original, repaired) - allowed)
    if bad:
        return False, f"changed line {bad[0]}, which was not flagged"
    issues = check_syntax(repaired, language)
    if issues:
        i = issues[0]
        return False, f"still does not compile: line {i.line}: {i.message}"
    return True, "ok"