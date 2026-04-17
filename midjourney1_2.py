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

# 步骤 0：初始化 last_message_id
last_message_id = None

# 步骤 1：发送 /imagine 命令（使用消息发送端点）
messages_url = f"https://discord.com/api/v10/channels/{channel_id}/messages"
payload = {
    "content": "/flying pig, pink, fluffy wings, Ghibli art style, soft painterly lighting, blue sky and beautiful clouds, dreamy magical world, inspired by Hayao Miyazaki animation --ar 16:9"
}

print("Payload:", json.dumps(payload, indent=2))
print("Headers:", headers)
response = requests.post(messages_url, json=payload, headers=headers)
if response.status_code == 200:
    print("Successfully sent /imagine command")
    time.sleep(1)  # 等待消息同步
    response = requests.get(messages_url + "?limit=1", headers=headers)
    if response.status_code == 200:
        messages = response.json()
        if messages:
            last_message_id = messages[0]["id"]
            print(f"Last message ID set to: {last_message_id}")
else:
    print(f"Failed to send command: {response.status_code} - {response.text}")
    exit()

# 步骤 2：轮询获取结果
messages_url = f"https://discord.com/api/v10/channels/{channel_id}/messages?limit=50"
max_attempts = 30  # 最多轮询 30 次（约 2.5 分钟）
attempt = 0

while attempt < max_attempts:
    response = requests.get(messages_url, headers=headers)
    if response.status_code != 200:
        print(f"Failed to fetch messages: {response.status_code} - {response.text}")
        break

    messages = response.json()
    for msg in messages:
        print(f"Message ID: {msg['id']}, Author: {msg.get('author', {}).get('id')}, Content: {msg.get('content')}")
        if last_message_id and msg["id"] <= last_message_id:
            continue
        if msg.get("author", {}).get("id") == "936929561302675456" and "attachments" in msg:
            image_url = msg["attachments"][0]["url"]
            print(f"Image generated successfully! URL: {image_url}")
            exit()

    print(f"Attempt {attempt + 1}/{max_attempts}: Waiting for image generation...")
    time.sleep(5)  # 每 5 秒轮询一次
    attempt += 1

print("Timeout: Image generation took too long or failed.")