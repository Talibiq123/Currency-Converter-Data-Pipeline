from config.config import API_KEY, BASE_URL
import requests
import json
from datetime import datetime
import os

today = datetime.now()

year = today.strftime("%Y")
month = today.strftime("%B")
day = today.strftime("%d")

endpoint = "historical"
url = BASE_URL + endpoint

headers = {
    "apikey": API_KEY
}

params = {
    "date": "2024-12-31",
    "base_currency": "USD",
    "currencies": "INR,USD,EUR,GBP,CAD,SAR,AED",
    "type": "fiat"
}

response = requests.get(url, headers=headers, params=params)
response.raise_for_status()

data = response.json()

current_path = os.path.dirname(__file__)
path = f"response\\{endpoint}\\{year}\\{month}\\{day}"
file_name = f"{endpoint}.json"

combined_path = os.path.join(current_path, path)

os.makedirs(combined_path, exist_ok=True)

file_path = os.path.join(combined_path, file_name)

with open(file_path, "w") as file:
    json.dump(data, file, indent=4)

print(response.status_code)
print(data)
