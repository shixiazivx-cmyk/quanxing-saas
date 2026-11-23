import requests
import os

TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwidGVuYW50X2lkIjoyLCJleHAiOjE3OTU0NDQyNjl9.ejouDFRMjKZGy2Ez8_hDtj9xDMWMhwj834SsuGH_bkk"

url = "http://127.0.0.1:8000/documents/upload"
headers = {
    "Authorization": f"Bearer {TOKEN}"
}

# 确保路径和真实文件完全一致
file_path = "C:/Users/23995/Desktop/test.txt" 

# 自动获取真实的文件名（比如 test.txt）
file_name = os.path.basename(file_path)

with open(file_path, "rb") as f:
    # 使用真实的 file_name 和 text/plain 类型
    files = {"file": (file_name, f, "text/plain")}
    response = requests.post(url, headers=headers, files=files)

print("状态码:", response.status_code)
print("返回内容:", response.text)