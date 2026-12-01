#!/usr/bin/env python3
import subprocess
import re

def get_diff():
    result = subprocess.run(['git', 'diff', 'origin/main', '--', 'crates/ruckcode-app/Cargo.lock'], capture_output=True, text=True)
    return result.stdout

def parse_diff(diff):
    # Split by hunk
    hunks = re.split(r'^@@', diff, flags=re.MULTILINE)
    packages = {}
    
    for hunk in hunks:
        if not hunk.strip():
            continue
            
        lines = hunk.splitlines()
        current_pkg = None
        
        # A hunk might contain multiple packages if they are close, 
        # but usually one hunk is one change.
        # In Cargo.lock, a change in version is preceded by name = "..."
        
        # Let's track the current package name in the hunk context
        for line in lines:
            if line.startswith(' name = "'):
                current_pkg = line.split('"')[1]
            elif line.startswith('-version = "') and current_pkg:
                old_ver = line.split('"')[1]
                # We need to find the corresponding +version line
                # This is a bit naive but should work for Cargo.lock diffs
                packages[current_pkg] = {'old': old_ver}
            elif line.startswith('+version = "') and current_pkg:
                new_ver = line.split('"')[1]
                if current_pkg in packages:
                    packages[current_pkg]['new'] = new_ver
                else:
                    # This might happen if name was in a different hunk, 
                    # but name and version should be in the same hunk if they are close.
                    # However, 'name' might not be changed, so it's context.
                    pass

    # Let's refine: the diff shows the whole [[package]] block context.
    # If 'version' changes, 'name' is likely in the context.
    
    # Let's try a different approach.
    # 1. Find all lines starting with -version = "X"
    # 2. Find all lines starting with +version = "Y"
    # 3. For each, find the name in the same hunk.
    
    return packages

# Let's just use a simpler, more direct way to get the info from the diff.
def parse_diff_v2(diff):
    changed_packages = {}
    
    # Split diff into hunks
    hunks = re.split(r'^@@', diff, flags=re.MULTILINE)
    
    for hunk in hunks:
        lines = hunk.splitlines()
        pkg_name = None
        old_version = None
        new_version = None
        
        for line in lines:
            if line.startswith(' name = "'):
                pkg_name = line.split('"')[1]
            elif line.startswith('-version = "'):
                old_version = line.split('"')[1]
            elif line.startswith('+version = "'):
                new_version = line.split('"')[1]
            
            if pkg_name and old_version and new_version:
                changed_packages[pkg_name] = (old_version, new_version)
                # Reset for next package in same hunk if any
                pkg_name = None
                old_version = None
                new_version = None
                
    return changed_packages

if __name__ == "__main__":
    diff = get_diff()
    changed = parse_diff_v2(diff)
    for pkg, (old, new) in changed.items():
        print(f"{pkg}: {old} -> {new}")
