import requests
import os

# 你的 Token
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwidGVuYW50X2lkIjoyLCJleHAiOjE3OTUzNTQ4MjZ9.WcSoF-mcb3me169O79g7ktJt50aQD8Bs0BV9czpPEzI"

url = "http://127.0.0.1:8000/documents/upload"
headers = {
    "Authorization": f"Bearer {TOKEN}"
}

# 1. 确认桌面上到底有没有这个文件（这里假设你桌面上确实有个叫 test.txt 的文件）
file_path = "C:/Users/23995/Desktop/test.txt" 

# 2. 让代码自己提取真实文件名，千万别手敲了
file_name = os.path.basename(file_path)

with open(file_path, "rb") as f:
    # 3. 使用真实的 file_name，并告诉服务器这是纯文本 (text/plain)
    files = {"file": (file_name, f, "text/plain")}
    response = requests.post(url, headers=headers, files=files)

print("状态码:", response.status_code)
print("返回内容:", response.text)