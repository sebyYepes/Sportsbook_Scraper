import os
import requests


BASE_URL = "https://api.the-odds-api.com/v4"

#environment variable stored on the os
api_key = "11588887538345a0e750b1f0412171ff"

if not api_key:
    #os command to crash the program if the var don't exist
    raise RuntimeError("ODDS_API_KEY env var not set.")


url = f"{BASE_URL}/sports/"
params = {"apiKey": api_key}

#returns a response object
resp = requests.get(url, params=params, timeout=30)
resp.raise_for_status()

print("Quota headers:")
print("x-requests-last:", resp.headers.get("x-requests-last"))
print("x-requests-used:", resp.headers.get("x-requests-used"))
print("x-requests-remaining:", resp.headers.get("x-requests-remaining"))

sports = resp.json()
print(f"\nFound {len(sports)} sports. Showing first 10:\n")
for s in sports[:10]:
    print(s.get("key"), "-", s.get("title"))