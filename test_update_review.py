#!/usr/bin/env python3
import requests
import sys

BASE_URL = "http://localhost:9099"

# 创建用户
user_data = {
    "username": "testupdate1",
    "email": "testupdate1@test.com",
    "password": "Test123!",
    "full_name": "Test Update User"
}

# 注册
resp = requests.post(f"{BASE_URL}/api/v1/auth/register", json=user_data)
if resp.status_code != 201:
    print(f"User might already exist, trying to login directly...")

# HTTP Basic Auth不需要登录，直接使用用户名密码
import base64
auth_str = f'{user_data["username"]}:{user_data["password"]}'
token = base64.b64encode(auth_str.encode()).decode()
headers = {"Authorization": f"Basic {token}"}

# 创建评论
review_data = {
    "rating": 5,
    "comment": "Original review for testing"
}

import random
product_id = random.randint(10, 100)
review_resp = requests.post(f"{BASE_URL}/api/v1/products/{product_id}/reviews/", 
                           json=review_data, headers=headers)
if review_resp.status_code != 201:
    print(f"Failed to create review: {review_resp.status_code} - {review_resp.text}")
    sys.exit(1)

review_id = review_resp.json()["id"]
print(f"Created review ID: {review_id}")

# 尝试更新评论
update_data = {
    "rating": 4,
    "comment": "Updated review"
}

update_resp = requests.put(f"{BASE_URL}/api/v1/reviews/{review_id}", 
                          json=update_data, headers=headers)

print(f"Update status: {update_resp.status_code}")
if update_resp.status_code != 200:
    print(f"Update failed: {update_resp.text}")
else:
    print(f"Update successful: {update_resp.json()}")