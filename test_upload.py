import requests
import os

# 填入你最新的 Token（旧的可能过期了，建议重新登录获取）
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwidGVuYW50X2lkIjoyLCJleHAiOjE3OTU3MDM1Mjh9.arMDPkRWDuOb1uaOJz4m60RRw4fpKyH-qoHELFD6gew"

url = "http://127.0.0.1:8000/documents/upload"
headers = {
    "Authorization": f"Bearer {TOKEN}"
}

# 1. 真实文件路径
file_path = r"C:\Users\23995\Desktop\选集第一卷.docx" 

# 2. 自动获取真实的文件名
file_name = os.path.basename(file_path)

# 3. 先打开文件，再构建 files 字典发请求
with open(file_path, "rb") as f:
    # 使用真实的 file_name，并把文件类型改为 Word 的标准类型
    files = {
        "file": (
            file_name, 
            f, 
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
    }
    response = requests.post(url, headers=headers, files=files)

print("状态码:", response.status_code)
print("返回内容:", response.text)