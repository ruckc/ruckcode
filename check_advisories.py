#!/usr/bin/env python3
import subprocess
import json
import sys

def query_osv(package, version, ecosystem="npm"):
    url = "https://api.osv.dev/v1/query"
    data = {
        "version": version,
        "package": {
            "name": package,
            "ecosystem": ecosystem
        }
    }
    try:
        result = subprocess.run(
            ["curl", "-s", "-X", "POST", "-H", "Content-Type: application/json", "-d", json.dumps(data), url],
            capture_output=True, text=True, check=True
        )
        return json.loads(result.stdout)
    except Exception as e:
        print(f"Error querying OSV for {package}@{version}: {e}", file=sys.stderr)
        return {}

def main():
    packages = [
        ("@agentclientprotocol/sdk", "2.12.0"),
        ("@ruckc/truss-chat", "1.55.1"),
        ("@ruckc/truss-code", "1.55.1"),
        ("@ruckc/truss-markdown", "1.55.1"),
        ("@ruckc/truss-ui", "1.55.1"),
        ("@tauri-apps/api", "2.13.0"),
        ("@sveltejs/kit", "3.4.1"),
        ("@sveltejs/vite-plugin-svelte", "7.3.2"),
        ("@tauri-apps/cli", "2.13.0"),
        ("@types/node", "26.6.11"),
        ("eslint", "10.16.0"),
        ("svelte", "5.59.2"),
        ("typescript-eslint", "8.74.0"),
        ("vite", "8.4.0"),
        ("vitest", "5.1.2"),
        ("@eslint-community/regexpp", "4.12.4"),
        ("@eslint/config-array", "0.23.7"),
        ("@oxc-project/types", "0.160.0"),
        ("brace-expansion", "5.1.0"),
        ("cross-spawn", "7.1.0"),
        ("devalue", "6.0.4"),
        ("ignore", "7.0.17"),
        ("minimatch", "11.0.9"),
        ("postcss", "8.5.34"),
        ("source-map-js", "1.2.4"),
        ("tinybench", "6.2.5"),
        ("tinyexec", "1.4.0"),
    ]

    results = {}
    for pkg, ver in packages:
        print(f"Querying {pkg}@{ver}...")
        res = query_osv(pkg, ver)
        if res.get("vulns"):
            results[pkg] = res["vulns"]
    
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
