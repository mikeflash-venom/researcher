import requests
import time
import json

# 配置
token = "MTA4MDQzMjEzNzc0NTk5NzkwNg.GgPXFF.Ivs22BdZMnGtUGdzhrtNqQvEi74wgydInxYziA"  # 替换为你的 Discord Token
channel_id = "1086324096494747719"  # 你的 DM 频道 ID
headers = {
    "Authorization": token,
    "Content-Type": "application/json"
}

# 步骤 1：发送 /imagine 命令（使用消息发送端点）
messages_url = f"https://discord.com/api/v10/channels/{channel_id}/messages"
# payload = {
#     "content": "/imagine prompt:A futuristic city at night, cyberpunk style --ar 16:9 --v 6"
# }

payload = {
    "content": "/flying pig, pink, fluffy wings, Ghibli art style, soft painterly lighting, blue sky and beautiful clouds, dreamy magical world, inspired by Hayao Miyazaki animation --ar 16:9"
}


print("Payload:", json.dumps(payload, indent=2))
print("Headers:", headers)
response = requests.post(messages_url, json=payload, headers=headers)
if response.status_code == 200:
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
        if msg.get("author", {}).get("id") == "936929561302675456" and "attachments" in msg:
            image_url = msg["attachments"][0]["url"]
            print(f"Image generated successfully! URL: {image_url}")
            exit()

    print(f"Attempt {attempt + 1}/{max_attempts}: Waiting for image generation...")
    time.sleep(10)  # 每 10 秒轮询一次
    attempt += 1

print("Timeout: Image generation took too long or failed.")