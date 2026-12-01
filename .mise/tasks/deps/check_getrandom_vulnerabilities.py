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
        print(f"Checking {pkg}...")
        if old_ver:
            print(f"  Old: {old_ver}")
            res_old = query_osv(pkg, old_ver)
            if res_old and 'vulns' in res_old:
                print(f"    FOUND VULNS in old version {old_ver}:")
                for v in res_old['vulns']:
                    print(f"      - {v.get('id')}")
            else:
                print(f"    No vulns in old version {old_ver}")
        
        if new_ver:
            print(f"  New: {new_ver}")
            res_new = query_osv(pkg, new_ver)
            if res_new and 'vulns' in res_new:
                print(f"    FOUND VULNS in new version {new_ver}:")
                for v in res_new['vulns']:
                    print(f"      - {v.get('id')}")
            else:
                print(f"    No vulns in new version {new_ver}")
        print("-" * 20)

if __name__ == "__main__":
    packages_to_check = [
        ("getrandom", "0.4.3", "0.3.4"),
    ]
    main(packages_to_check)
