import json
import subprocess

packages_to_check = [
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
    ("rolldown", "1.3.4"),
    ("devalue", "6.0.4"),
    ("brace-expansion", "5.1.0"),
    ("cross-spawn", "7.1.0"),
    ("ignore", "7.0.17"),
    ("minimatch", "11.0.9"),
    ("postcss", "8.5.34"),
    ("source-map-js", "1.2.4"),
    ("tinybench", "6.2.5"),
    ("tinyexec", "1.4.0"),
]

def check_package(name, version):
    payload = {
        "version": version,
        "package": {"name": name, "ecosystem": "npm"}
    }
    try:
        process = subprocess.Popen(['curl', '-s', 'https://api.osv.dev/v1/query', '-d', json.dumps(payload)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        stdout, stderr = process.communicate()
        if stdout:
            return json.loads(stdout)
    except Exception as e:
        print(f"Error checking {name}@{version}: {e}")
    return None

results = {}
for name, version in packages_to_check:
    res = check_package(name, version)
    if res and res.get('vulns'):
        results[f"{name}@{version}"] = res['vulns']

print(json.dumps(results, indent=2))
