import subprocess

def debug_diff():
    diff = subprocess.check_output(["git", "diff", "origin/main", "app/pnpm-lock.yaml"], text=True)
    for line in diff.splitlines():
        if "'@agentclientprotocol/sdk" in line:
            print(f"DEBUG: {repr(line)}")

debug_diff()
