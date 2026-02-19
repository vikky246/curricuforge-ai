import requests

url = "http://127.0.0.1:5000/generate"

# missing most fields
payload = {"skill":"Python"}
resp = requests.post(url, json=payload)
print(resp.status_code)
print(resp.json())
