from config.config import API_KEY, BASE_URL
import requests

url = BASE_URL + "convert"
headers = {
    "apikey" : API_KEY
}

params = {
    "value": 1,
    "from": "INR",     
    "to": "USD"        
}


response = requests.get(url, headers=headers, params=params)
response.raise_for_status()

data = response.json()

print(data)
