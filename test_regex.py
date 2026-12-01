import re

line = "-  '@agentclientprotocol/sdk@2.9.1':"
pattern = re.compile(r"^([+-])\s+'([^']+)'")
match = pattern.match(line)
if match:
    print(f"Matched: {match.groups()}")
    content = match.group(2)
    print(f"Content: {content}")
    # Split by last @
    parts = content.rsplit('@', 1)
    print(f"Parts: {parts}")
else:
    print("No match")
