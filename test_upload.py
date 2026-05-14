import httpx

# Test 1: Upload grades
print("=== Test 1: Upload Grades ===")
url = 'http://localhost:8000/imports/upload'
with open(r'C:\Users\NoLimit\Desktop\web-servis-2\Группа 1.xls', 'rb') as f:
    files = {'file': ('Группа 1.xls', f)}
    r = httpx.post(url, files=files, timeout=60)
    print(f'Status: {r.status_code}')
    print(r.text)

# Test 2: Upload curriculum
print("\n=== Test 2: Upload Curriculum ===")
with open(r'C:\Users\NoLimit\Desktop\web-servis-2\План АСУ-22-1б.xls', 'rb') as f:
    files = {'file': ('План АСУ-22-1б.xls', f)}
    r = httpx.post(url, files=files, timeout=60)
    print(f'Status: {r.status_code}')
    print(r.text)

# Test 3: Get results
print("\n=== Test 3: Get Results ===")
r = httpx.get('http://localhost:8000/calculations/results/default-group', timeout=30)
print(f'Status: {r.status_code}')
print(r.text[:1000])