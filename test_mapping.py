import httpx
import re

# Check what the curriculum mapping looks like
r = httpx.get('http://localhost:8000/disciplines/')
print('Status:', r.status_code)
if r.status_code == 200:
    discs = r.json()
    # Show codes and their extracted numbers
    for d in discs[:20]:
        code = d.get('code', '')
        match = re.search(r'(\d+)$', code) if code else None
        num = int(match.group(1)) if match else None
        print(f"Code: {code}, Num: {num}, Name: {d.get('name', '')[:40]}")