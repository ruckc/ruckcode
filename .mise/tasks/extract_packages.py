import subprocess
import re
import json

def get_changed_packages():
    try:
        diff = subprocess.check_output(["git", "diff", "origin/main", "app/pnpm-lock.yaml"], text=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running git diff: {e}")
        return []

    # Pattern to match:
    # -  '@package@version':
    # +  '@package@version':
    
    pattern = re.compile(r"^([+-])\s+'([^']+)'")
    
    changes = {} # pkg -> {old: ver, new: ver}
    
    for line in diff.splitlines():
        match = pattern.match(line)
        if match:
            sign = match.group(1)
            full_pkg = match.group(2)
            
            # The line might be '@pkg@ver': or '@pkg@ver(transitive)':
            # We want to split at the LAST '@' that is followed by a version number.
            
            # Let's try to find the last '@' that separates pkg from version.
            # If it's @scope/pkg@version, there are two '@'.
            # The version is after the last '@'.
            
            parts = full_pkg.rsplit('@', 1)
            if len(parts) != 2:
                continue
                
            pkg, ver_with_transitive = parts
            
            # ver_with_transitive might be '2.12.0(zod@4.6.7)'
            # We only want the '2.12.0' part.
            ver = ver_with_transitive.split('(')[0]
            
            if pkg not in changes:
                changes[pkg] = {}
            
            if sign == '+':
                changes[pkg]['new'] = ver
            else:
                changes[pkg]['old'] = ver
                
    final_changes = []
    for pkg, vers in changes.items():
        if 'new' in vers:
            old_ver = vers.get('old', 'not present')
            final_changes.append((pkg, old_ver, vers['new']))
            
    return final_changes

if __name__ == "__main__":
    changes = get_changed_packages()
    # Filter out entries where pkg is empty or doesn't look like a package
    # and avoid duplicates.
    seen = set()
    filtered_changes = []
    for c in changes:
        if c[0] != "" and not c[0].startswith("types/") and c not in seen:
            filtered_changes.append(c)
            seen.add(c)
            
    print(json.dumps(filtered_changes))
