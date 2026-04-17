from flask import Flask, render_template, request
import requests
import time
import json

app = Flask(__name__)

# 配置
token = "MTA4MDQzMjEzNzc0NTk5NzkwNg.GgPXFF.Ivs22BdZMnGtUGdzhrtNqQvEi74wgydInxYziA"  # 替换为你的 Discord Token
channel_id = "1086324096494747719"  # 替换为你的 Channel ID
headers = {
    "Authorization": token,
    "Content-Type": "application/json"
}
application_id = "936929561302675456"  # Midjourney 的 Application ID
command_id = "938956540159881230"  # /imagine 命令的 ID（需更新）
command_version = "1237876415471554623"  # /imagine 命令的 version（需更新）

@app.route("/", methods=["GET", "POST"])
def index():
    image_url = None
    error = None

    if request.method == "POST":
        # 获取用户输入的 content
        content = request.form.get("content")
        if not content:
            error = "Please enter a prompt."
            return render_template("index.html", image_url=image_url, error=error)

        # 清理用户输入
        content = content.replace("/imagine", "").replace("prompt:", "").strip()
        full_prompt = f"{content} --ar 16:9 --v 6"

        # 步骤 1：使用 Interactions API 发送 /imagine 命令
        interactions_url = "https://discord.com/api/v10/interactions"
        payload = {
            "type": 2,  # Application Command
            "application_id": application_id,
            "channel_id": channel_id,
            "session_id": "random_session_id",  # 临时值，需改进
            "data": {
                "id": command_id,
                "name": "imagine",
                "type": 1,
                "options": [
                    {
                        "type": 3,  # String
                        "name": "prompt",
                        "value": full_prompt
                    }
                ],
                "version": command_version
            }
        }

        print("Sending interaction payload:", json.dumps(payload, indent=2))
        response = requests.post(interactions_url, json=payload, headers=headers)
        if response.status_code != 204:  # 204 表示成功
            error = f"Failed to send interaction: {response.status_code} - {response.text}"
            print(error)  # 打印详细错误
            return render_template("index.html", image_url=image_url, error=error)

        print("Interaction sent successfully, starting polling...")

        # 步骤 2：轮询获取结果
        messages_url = f"https://discord.com/api/v10/channels/{channel_id}/messages?limit=50"
        max_attempts = 60  # 最多轮询 60 次（约 5 分钟）
        attempt = 0

        while attempt < max_attempts:
            response = requests.get(messages_url, headers=headers)
            if response.status_code != 200:
                error = f"Failed to fetch messages: {response.status_code} - {response.text}"
                print(error)
                return render_template("index.html", image_url=image_url, error=error)

            messages = response.json()
            for msg in messages:
                print(f"Checking message: ID={msg['id']}, Content={msg.get('content')}")
                if msg.get("author", {}).get("id") == "936929561302675456" and "attachments" in msg:
                    if content.lower() in msg.get("content", "").lower():
                        image_url = msg["attachments"][0]["url"]
                        print(f"Image generated successfully! URL: {image_url}")
                        return render_template("index.html", image_url=image_url, error=error)
                    else:
                        print(f"Skipping mismatched prompt: {msg.get('content')}")

            print(f"Attempt {attempt + 1}/{max_attempts}: Waiting for image generation...")
            time.sleep(5)  # 每 5 秒轮询一次
            attempt += 1

        error = "Timeout: Image generation took too long or failed. Please check Discord manually."
        return render_template("index.html", image_url=image_url, error=error)

    return render_template("index.html", image_url=image_url, error=error)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)