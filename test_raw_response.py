#!/usr/bin/env python3
import requests
import json

# Direct API call without any wrapper
url = "http://localhost:9099/api/v1/reviews/91"  # 使用之前创建的review ID

# 使用基础认证
auth = ('testupdate1', 'Test123!')

# 发送PUT请求
response = requests.put(url, 
                       auth=auth,
                       json={"rating": 3, "comment": "Testing raw response"})

print(f"Status Code: {response.status_code}")
print(f"Headers: {response.headers}")
print(f"Raw Text: {response.text}")

if response.status_code == 200:
    try:
        data = response.json()
        print(f"JSON: {json.dumps(data, indent=2)}")
    except:
        print("Cannot parse as JSON")