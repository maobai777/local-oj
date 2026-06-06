"""
Judge engine — compile, execute, and compare outputs.
Supports: C, C++, Java, Python, JavaScript (Node.js)
"""

import subprocess
import tempfile
import os
import shutil
import time
import platform
from pathlib import Path

TEMP_DIR = Path(tempfile.gettempdir()) / "oj_judge"

# Language configs
LANG_CONFIG = {
    "c": {
        "ext": ".c",
        "compile": ["gcc", "{src}", "-o", "{out}", "-Wall", "-O2"],
        "run": ["{out}"],
        "compiled": True,
    },
    "cpp": {
        "ext": ".cpp",
        "compile": ["g++", "{src}", "-o", "{out}", "-Wall", "-O2", "-std=c++17"],
        "run": ["{out}"],
        "compiled": True,
    },
    "java": {
        "ext": ".java",
        "compile": ["javac", "{src}"],
        "run": ["java", "-cp", "{dir}", "Main"],
        "compiled": True,
        "src_filename": "Main.java",
    },
    "python": {
        "ext": ".py",
        "compile": None,
        "run": ["python", "{src}"],
        "compiled": False,
    },
    "javascript": {
        "ext": ".js",
        "compile": None,
        "run": ["node", "{src}"],
        "compiled": False,
    },
}

# Verdict constants
AC = "Accepted"
WA = "Wrong Answer"
TLE = "Time Limit Exceeded"
RE = "Runtime Error"
CE = "Compilation Error"
SE = "System Error"


def ensure_temp_dir():
    if TEMP_DIR.exists():
        shutil.rmtree(TEMP_DIR, ignore_errors=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)


def compile_source(language: str, src_path: str, out_path: str) -> tuple[bool, str]:
    """Compile source code. Returns (success, error_message)."""
    config = LANG_CONFIG[language]
    if not config["compiled"]:
        return True, ""

    compile_cmd = [arg.format(src=src_path, out=out_path, dir=str(Path(src_path).parent))
                   for arg in config["compile"]]

    try:
        result = subprocess.run(
            compile_cmd,
            capture_output=True,
            text=True,
            timeout=15,
        )
        if result.returncode != 0:
            return False, result.stderr or result.stdout or "Compilation failed"
        return True, ""
    except subprocess.TimeoutExpired:
        return False, "Compilation timed out"
    except FileNotFoundError:
        return False, f"Compiler not found: {compile_cmd[0]}"


def run_testcase(language: str, exe_path: str, src_path: str,
                 input_data: str, time_limit_ms: int) -> dict:
    """Run a single test case. Returns {verdict, output, error, runtime_ms}."""
    config = LANG_CONFIG[language]
    run_cmd = [arg.format(src=src_path, out=exe_path, dir=str(Path(src_path).parent))
               for arg in config["run"]]

    start = time.perf_counter()
    try:
        result = subprocess.run(
            run_cmd,
            input=input_data,
            capture_output=True,
            text=True,
            timeout=time_limit_ms / 1000.0,
        )
        runtime_ms = (time.perf_counter() - start) * 1000

        if result.returncode != 0:
            return {
                "verdict": RE,
                "output": result.stdout,
                "error": result.stderr or f"Exit code: {result.returncode}",
                "runtime_ms": round(runtime_ms, 2),
            }

        return {
            "verdict": AC,  # tentative, comparison happens later
            "output": result.stdout,
            "error": result.stderr,
            "runtime_ms": round(runtime_ms, 2),
        }
    except subprocess.TimeoutExpired:
        runtime_ms = (time.perf_counter() - start) * 1000
        return {
            "verdict": TLE,
            "output": "",
            "error": f"Time limit exceeded ({time_limit_ms}ms)",
            "runtime_ms": round(runtime_ms, 2),
        }
    except Exception as e:
        return {
            "verdict": SE,
            "output": "",
            "error": str(e),
            "runtime_ms": 0,
        }


def normalize_output(text: str) -> str:
    """Normalize output for comparison."""
    if text is None:
        return ""
    # Strip trailing whitespace from each line, then trailing newlines
    lines = [line.rstrip() for line in text.splitlines()]
    # Remove trailing empty lines
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def judge(problem_id: str, language: str, source_code: str, testcases: list,
          time_limit_ms: int = 2000) -> dict:
    """
    Full judging pipeline.
    Returns {
        verdict: overall verdict,
        total: total test cases,
        passed: number passed,
        details: [{verdict, runtime_ms, input, expected, output, error}, ...]
    }
    """
    if language not in LANG_CONFIG:
        return {
            "verdict": SE,
            "total": 0,
            "passed": 0,
            "error": f"Unsupported language: {language}",
            "details": [],
        }

    ensure_temp_dir()
    config = LANG_CONFIG[language]

    # Prepare source file
    src_filename = config.get("src_filename", f"Main{config['ext']}")
    src_path = TEMP_DIR / src_filename
    src_path.write_text(source_code, encoding="utf-8")

    # Handle Java: class name must match filename
    if language == "java":
        # Ensure source code has "public class Main"
        if "public class Main" not in source_code and "class Main" not in source_code:
            source_code = source_code.replace(
                "public class ", "class Main // original: "
            )
            if "class Main" not in source_code:
                source_code = source_code.replace(
                    "class ", "class Main // original: ", 1
                )
            src_path.write_text(source_code, encoding="utf-8")

    # Compile
    exe_path = str(TEMP_DIR / "program")
    if platform.system() == "Windows":
        exe_path += ".exe"

    success, error = compile_source(language, str(src_path), exe_path)
    if not success:
        return {
            "verdict": CE,
            "total": len(testcases),
            "passed": 0,
            "error": error,
            "details": [],
        }

    # Run test cases
    details = []
    passed = 0
    for tc in testcases:
        result = run_testcase(language, exe_path, str(src_path),
                              tc["input"], time_limit_ms)

        # Only compare if execution succeeded
        if result["verdict"] == AC:
            actual = normalize_output(result["output"])
            expected = normalize_output(tc["expected"])
            if actual == expected:
                result["verdict"] = AC
                passed += 1
            else:
                result["verdict"] = WA

        details.append({
            "verdict": result["verdict"],
            "runtime_ms": result["runtime_ms"],
            "input": tc["input"],
            "expected": tc.get("expected", ""),
            "output": result["output"],
            "error": result["error"],
        })

    # Overall verdict
    if all(d["verdict"] == AC for d in details):
        overall = AC
    elif any(d["verdict"] == CE for d in details):
        overall = CE
    elif any(d["verdict"] == TLE for d in details):
        overall = TLE
    elif any(d["verdict"] == RE for d in details):
        overall = RE
    elif any(d["verdict"] == WA for d in details):
        overall = WA
    else:
        overall = SE

    # Cleanup
    shutil.rmtree(TEMP_DIR, ignore_errors=True)

    return {
        "verdict": overall,
        "total": len(testcases),
        "passed": passed,
        "error": error if overall == CE else "",
        "details": details,
    }
