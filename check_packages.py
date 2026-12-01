#!/usr/bin/env python3
import subprocess
import re
import json

def get_diff(file_path):
    cmd = f"git diff origin/main -- {file_path}"
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout

def parse_package_json_changes(diff):
    changes = {}
    lines = diff.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].startswith('-') and not lines[i].startswith('---') and ':' in lines[i]:
            old_line = lines[i]
            if i + 1 < len(lines) and lines[i+1].startswith('+') and not lines[i+1].startswith('+++'):
                new_line = lines[i+1]
                
                old_match = re.search(r'["\']([^"\']+)["\']:\s*["\']([^"\']+)["\']', old_line)
                new_match = re.search(r'["\']([^"\']+)["\']:\s*["\']([^"\']+)["\']', new_line)
                
                if old_match and new_match and old_match.group(1) == new_match.group(1):
                    pkg = old_match.group(1)
                    old_ver = old_match.group(2)
                    new_ver = new_match.group(2)
                    changes[pkg] = (old_ver, new_ver)
                    i += 1
        i += 1
    return changes

def parse_lockfile_more_robustly(diff):
    changes = {}
    lines = diff.splitlines()
    
    i = 0
    while i < len(lines):
        if lines[i].startswith('-') and 'version:' in lines[i]:
            old_ver_line = lines[i]
            if i + 1 < len(lines) and lines[i+1].startswith('+') and 'version:' in lines[i+1]:
                new_ver_line = lines[i+1]
                
                old_ver = old_ver_line.split('version:')[1].strip()
                new_ver = new_ver_line.split('version:')[1].strip()
                
                # Find the package name by looking backwards
                pkg_name = None
                for j in range(i - 1, -1, -1):
                    line = lines[j].strip()
                    if line.endswith(':'):
                        if line not in ['dependencies:', 'devDependencies:', 'peerDependencies:', 'optionalDependencies:', 'engines:', 'resolution:', 'integrity:', 'cpu:', 'os:', 'libc:', 'importers:', 'snapshots:']:
                            pkg_name = line[:-1].strip().strip('"').strip("'")
                            break
                
                if pkg_name:
                    match = re.match(r'^((?:@[^/]+/[^@]+)|[^@]+)@[\d\.]+', pkg_name)
                    if match:
                        pkg_name = match.group(1)
                    elif '@' in pkg_name:
                        pass

                    changes[pkg_name] = (old_ver, new_ver)
                    i += 1
        i += 1
    return changes

def clean_version(ver):
    # Extract the version part from strings like "2.12.0(zod@4.6.7)"
    match = re.match(r'^([\d\.]+)', ver)
    if match:
        return match.group(1)
    return ver

if __name__ == "__main__":
    pkg_json_diff = get_diff("app/package.json")
    lockfile_diff = get_diff("app/pnpm-lock.yaml")
    
    direct_changes = parse_package_json_changes(pkg_json_diff)
    transitive_changes = parse_lockfile_more_robustly(lockfile_diff)
    
    all_changes = {}
    # Direct changes take precedence
    for pkg, (old, new) in direct_changes.items():
        all_changes[pkg] = (clean_version(old), clean_version(new))
        
    for pkg, (old, new) in transitive_changes.items():
        if pkg not in all_changes:
            all_changes[pkg] = (clean_version(old), clean_version(new))
            
    print(json.dumps(all_changes, indent=2))
