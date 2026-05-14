import httpx

# Test default-group
r = httpx.get('http://localhost:8000/calculations/results/default-group')
print('Status:', r.status_code)
data = r.json()
print('Response:', data)