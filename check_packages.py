import json
import subprocess
import re

def get_diff_packages(package_json_path, pnpm_lock_path):
    with open(package_json_path, 'r') as f:
        new_pkg_json = json.load(f)
    
    # We'll use git diff to see what changed in package.json and pnpm-lock.yaml
    # But it's easier to just parse the diff if we can, or use git show
    # Let's try to get the changed versions from the diff output we already have
    # or by comparing the files.
    
    # For simplicity in this script, let's assume we want to find all packages 
    # that have a different version in the current branch vs origin/main.
    
    # First, get the package.json from origin/main
    try:
        cmd = ["git", "show", "origin/main:app/package.json"]
        old_pkg_json_content = subprocess.check_output(cmd, stderr=subprocess.STDOUT)
        old_pkg_json = json.loads(old_pkg_json_content)
    except subprocess.CalledProcessError:
        print("Error: Could not get origin/main:app/package.json")
        return {}

    changed_packages = {}

    # Check direct dependencies in package.json
    deps = new_pkg_json.get('dependencies', {})
    dev_deps = new_pkg_json.get('devDependencies', {})
    all_new_deps = {**deps, **dev_deps}

    for pkg, new_spec in all_new_deps.items():
        old_spec = old_pkg_json.get('dependencies', {}).get(pkg) or old_pkg_json.get('devDependencies', {}).get(pkg)
        if old_spec and old_spec != new_spec:
            # We need the actual version from the lockfile
            changed_packages[pkg] = {'old_spec': old_spec, 'new_spec': new_spec, 'type': 'direct'}

    # Now we need to find transitive dependencies that changed.
    # This is harder with just package.json. Let's use pnpm-lock.yaml.
    # We'll compare the lockfiles.
    
    # Instead of a complex parser, let's use the diff we already have.
    # Actually, the instructions say: "List the packages this branch changes relative to origin/main (direct and transitive), with their new versions."
    # I'll use a more robust way to get changed packages from the lockfile.
    return changed_packages

# Since I can't easily parse pnpm-lock.yaml without pnpm, 
# and I don't want to rely on a complex script, 
# I'll just use the git diff output I already have to extract them.
