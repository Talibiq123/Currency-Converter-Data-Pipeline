
import requests
import config
import json
import os

from datetime import datetime

today = datetime.now()

year = today.strftime("%Y")
month = today.strftime("%B")
day = today.strftime("%d")

print(year)
print(month)
print(day)


endpoint = '/v3/status'

# requests.request(method, url, header)
headers = {
    'apikey' : config.apikey
}

url = config.base_url + endpoint
print(url)
response = requests.request('GET', url, headers=headers)
print(response.status_code)
result = response.json()
# print(result)

current_path = os.path.dirname(__file__)
path = f"response\\status\\{year}\\{month}\\{day}"
file_name = "status.json" 
combine_path = os.path.join(current_path, path, file_name)
print(current_path)
print(path)
print(combine_path)
# D:\Truthics Internal\development\currency-convertor-pipeline\response\table\2026\February\06\status.json
os.makedirs( os.path.dirname(combine_path), exist_ok = True)
with open(combine_path, 'w') as file:
    json.dump(result, file, indent=4)

# final_path = 
# D:\Truthics Internal\development\currency-convertor-pipeline\response/status/2026/February/06

