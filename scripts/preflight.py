"""Local CLI capability probe. Never reads a credential store or prints CLI output."""
import json
import shutil
import subprocess


def probe():
    cli = shutil.which("codex")
    result = {"cli_found": bool(cli), "account_access": "not_tested"}
    if not cli:
        return result
    for command, flags in {"add": ["--url", "--oauth-client-id"],
                           "login": ["--scopes"], "list": []}.items():
        try:
            proc = subprocess.run([cli, "mcp", command, "--help"],
                                  capture_output=True, text=True, timeout=10,
                                  errors="replace", stdin=subprocess.DEVNULL)
            help_text = proc.stdout + proc.stderr
            result[command] = {"available": proc.returncode == 0,
                               "options": {f: f in help_text for f in flags}}
        except (OSError, subprocess.TimeoutExpired):
            result[command] = {"available": None}
    return result


if __name__ == "__main__":
    print(json.dumps(probe(), indent=2))
