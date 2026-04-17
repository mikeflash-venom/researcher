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

        # 步骤 1：发送 /imagine 命令
        messages_url = f"https://discord.com/api/v10/channels/{channel_id}/messages"
        payload = {
            "content": f"/imagine prompt:{content}"
        }

        response = requests.post(messages_url, json=payload, headers=headers)
        if response.status_code != 200:
            error = f"Failed to send command: {response.status_code} - {response.text}"
            return render_template("index.html", image_url=image_url, error=error)

        # 步骤 2：轮询获取结果
        max_attempts = 30  # 最多轮询 30 次（约 5 分钟）
        attempt = 0

        while attempt < max_attempts:
            response = requests.get(messages_url + "?limit=50", headers=headers)
            if response.status_code != 200:
                error = f"Failed to fetch messages: {response.status_code} - {response.text}"
                return render_template("index.html", image_url=image_url, error=error)

            messages = response.json()
            for msg in messages:
                if msg.get("author", {}).get("id") == "936929561302675456" and "attachments" in msg:
                    image_url = msg["attachments"][0]["url"]
                    return render_template("index.html", image_url=image_url, error=error)

            time.sleep(10)  # 每 10 秒轮询一次
            attempt += 1

        error = "Timeout: Image generation took too long or failed."
        return render_template("index.html", image_url=image_url, error=error)

    return render_template("index.html", image_url=image_url, error=error)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)