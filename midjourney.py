import requests
import time
import json

# 配置
token = "MTA4MDQzMjEzNzc0NTk5NzkwNg.GgPXFF.Ivs22BdZMnGtUGdzhrtNqQvEi74wgydInxYziA"  # 替换为你在步骤 1 中获取的 Token
channel_id = "1086324096494747719"  # 从你的网页地址中提取1086324096494747719
headers = {
    "Authorization": token,
    "Content-Type": "application/json"
}

# 步骤 1：发送 /imagine 命令
imagine_url = "https://discord.com/api/v10/interactions"
# payload = {
#     "type": 2,
#     "application_id": "936929561302675456",  # Midjourney Bot 的应用 ID
#     "channel_id": channel_id,
#     "session_id": "123456789",  # 随机 session_id
#     "data": {
#         "version": "1118961510123847772",
#         "id": "938956540159881230",
#         "name": "imagine",
#         "type": 1,
#         "options": [
#             {
#                 "type": 3,
#                 "name": "prompt",
#                 "value": "A futuristic city at night, cyberpunk style --ar 16:9 --v 6"
#             }
#         ]
#     }
# }


payload = {
    "type": 2,
    "application_id": "936929561302675456",
    "channel_id": "108632409649477719",
    "session_id": "123456789",
    "data": {
        "id": "938956540159881230",
        "name": "imagine",
        "type": 1,
        "options": [
            {
                "type": 3,
                "name": "prompt",
                "value": "A futuristic city at night, cyberpunk style --ar 16:9 --v 6"
            }
        ]
    }
}


# 发送请求
response = requests.post(imagine_url, json=payload, headers=headers)
if response.status_code == 204:
    print("Successfully sent /imagine command")
else:
    print(f"Failed to send command: {response.status_code} - {response.text}")
    exit()

# 步骤 2：轮询获取结果
messages_url = f"https://discord.com/api/v10/channels/{channel_id}/messages?limit=50"
max_attempts = 30  # 最多轮询 30 次（约 5 分钟）
attempt = 0

while attempt < max_attempts:
    response = requests.get(messages_url, headers=headers)
    if response.status_code != 200:
        print(f"Failed to fetch messages: {response.status_code} - {response.text}")
        break

    messages = response.json()
    for msg in messages:
        # 检查是否为 Midjourney Bot 的消息
        if msg.get("author", {}).get("id") == "936929561302675456" and "attachments" in msg:
            image_url = msg["attachments"][0]["url"]
            print(f"Image generated successfully! URL: {image_url}")
            exit()

    print(f"Attempt {attempt + 1}/{max_attempts}: Waiting for image generation...")
    time.sleep(10)  # 每 10 秒轮询一次
    attempt += 1

print("Timeout: Image generation took too long or failed.")