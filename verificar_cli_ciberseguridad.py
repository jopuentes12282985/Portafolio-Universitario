"""Integration checks for the generated defensive educational utilities."""
import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

from publicar_ciberseguridad import PROJECTS, build


def execute(folder, arguments, payload=None):
    return subprocess.run(
        [sys.executable, "-B", str(folder / "main.py"), *arguments],
        input=payload, text=True, capture_output=True, timeout=30,
        cwd=folder,
    )


def check_project(folder):
    spec = importlib.util.spec_from_file_location("main", folder / "main.py")
    module = importlib.util.module_from_spec(spec)
    prior = sys.modules.get("main")
    sys.modules["main"] = module
    try:
        spec.loader.exec_module(module)
        original = module.analyze
        samples = []

        def capture(data):
            result = original(data)
            samples.append((copy.deepcopy(data), copy.deepcopy(result)))
            return result

        module.analyze = capture
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(str(folder / "test_main.py"), run_name="__main__")
    finally:
        if prior is None:
            sys.modules.pop("main", None)
        else:
            sys.modules["main"] = prior

    if not samples:
        raise AssertionError("no successful test input captured")
    data, expected = samples[0]
    payload = json.dumps(data)
    stdin = execute(folder, [], payload)
    assert stdin.returncode == 0, stdin.stderr
    result = json.loads(stdin.stdout)
    # Randomized examples have stable schemas rather than stable values.
    randomized = folder.name in {
        "cyber-pbkdf2-password-record", "cyber-secret-token-generator"
    }
    if randomized:
        assert isinstance(result, dict) and result.keys() == expected.keys()
    else:
        assert result == expected, (result, expected)
    input_path = folder / "integration-input.json"
    input_path.write_text(payload, encoding="utf-8")
    file_run = execute(folder, [str(input_path)])
    assert file_run.returncode == 0, file_run.stderr
    file_result = json.loads(file_run.stdout)
    if randomized:
        assert isinstance(file_result, dict) and file_result.keys() == expected.keys()
    else:
        assert file_result == expected
    invalid = execute(folder, [], "{invalid JSON")
    assert invalid.returncode == 2 and "Invalid input:" in invalid.stderr, invalid.stderr
    help_result = execute(folder, ["--help"])
    assert help_result.returncode == 0 and "usage:" in help_result.stdout.lower()
    assert all((folder / p).is_file() for p in ("README.md", "LICENSE", ".gitignore", "main.py", "test_main.py"))
    print("CLI PASS:", folder.name, flush=True)


def main():
    with tempfile.TemporaryDirectory() as path:
        root = Path(path)
        build(root)
        for name, *_ in PROJECTS:
            check_project(root / name)
    print("50 projects passed 4 CLI checks each: stdin, file, invalid JSON, help.")


if __name__ == "__main__":
    main()
