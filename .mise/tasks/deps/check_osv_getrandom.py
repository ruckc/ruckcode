#!/usr/bin/env python3
import json
import subprocess
import sys

def query_osv(package_name, version):
    query = {
        "version": version,
        "package": {"name": package_name, "ecosystem": "crates.io"}
    }
    try:
        process = subprocess.Popen(['curl', '-s', '-X', 'POST', '-d', json.dumps(query), 'https://api.osv.dev/v1/query'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        stdout, stderr = process.communicate()
        if stderr:
            return None
        return json.loads(stdout)
    except Exception as e:
        print(f"Error querying OSV for {package_name}@{version}: {e}", file=sys.stderr)
        return None

def main(packages):
    for pkg, old_ver, new_ver in packages:
        print(f"Checking {pkg}@{new_ver}...")
        result = query_osv(pkg, new_ver)
        if result and 'vulns' in result:
            print(f"  FOUND VULNS for {pkg}@{new_ver}:")
            for vuln in result['vulns']:
                print(f"    - {vuln.get('id')}: {vuln.get('summary', 'No summary')}")
        else:
            print(f"  No vulns found for {pkg}@{new_ver}")

if __name__ == "__main__":
    packages_to_check = [
        ("getrandom", "0.4.3", "0.3.4"),
    ]
    main(packages_to_check)
