#!/usr/bin/env python3
import subprocess
import re

def get_lockfile_packages(lockfile_path):
    packages = {}
    current_pkg = None
    with open(lockfile_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line.startswith('[[package]]'):
                current_pkg = None
            elif line.startswith('name = "') and current_pkg is None:
                current_pkg = line.split('"')[1]
                packages[current_pkg] = {'version': None}
            elif line.startswith('version = "') and current_pkg:
                packages[current_pkg]['version'] = line.split('"')[1]
    return packages

def get_diff_packages(lockfile_path_old, lockfile_path_new):
    old_pkgs = get_lockfile_packages(lockfile_path_old)
    new_pkgs = get_lockfile_packages(lockfile_path_new)
    
    changes = []
    
    # Packages that changed or were added
    for pkg, info in new_pkgs.items():
        new_ver = info['version']
        if pkg in old_pkgs:
            old_ver = old_pkgs[pkg]['version']
            if old_ver != new_ver:
                changes.append((pkg, old_ver, new_ver))
        else:
            changes.append((pkg, None, new_ver))
            
    # Packages that were removed (though unlikely in a Dependabot PR)
    for pkg, info in old_pkgs.items():
        if pkg not in new_pkgs:
            changes.append((pkg, info['version'], None))
            
    return changes

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        print("Usage: script.py <old_lockfile> <new_lockfile>")
        sys.exit(1)
        
    changes = get_diff_packages(sys.argv[1], sys.argv[2])
    for pkg, old, new in changes:
        print(f"{pkg}: {old} -> {new}")
