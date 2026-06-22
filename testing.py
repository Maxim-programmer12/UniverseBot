import requests

response = requests.get("https://v6.exchangerate-api.com/v6/50a091e682a968dba8d6f9f8/latest/USD")

print(response.json()["conversion_rates"])