from flask import Flask, render_template, request
import requests
import time
import json
from openai import OpenAI
import logging
from dotenv import load_dotenv
import os

# 配置日志
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# 加载环境变量
load_dotenv()
app = Flask(__name__)

# 配置
token = "MTA4MDQzMjEzNzc0NTk5NzkwNg.GgPXFF.Ivs22BdZMnGtUGdzhrtNqQvEi74wgydInxYziA"  # 替换为你的 Discord Token
channel_id = "1086324096494747719"  # 替换为你的 Channel ID
headers = {
    "Authorization": token,
    "Content-Type": "application/json"
}
application_id = "936929561302675456"  # Midjourney 的 Application ID
command_id = "938956540159881230"  # /imagine 命令的 ID（已更新）
command_version = "1237876415471554623"  # /imagine 命令的 version（已更新）


# DeepSeek API 配置
client = OpenAI(
    api_key="sk-SqWRGbOyR8WguubuS5XY9yo9RXqzD343bQ2C2m2kZ3h3DDbr",
    base_url="https://api.agicto.cn/v1"
)



# refine_and_translate_content 函数保持不变
# ...（原函数代码）
# DeepSeek 分类函数（保持不变）
def refine_and_translate_content(content: str) -> dict:
    # 清理用户输入
    content = content.replace("/imagine", "").replace("prompt:", "").strip()

    # 构造 Prompt
    prompt = """
        **你的角色**: 专业建筑规范分析助手，精通中国大陆建筑规范（如 GB 50016-2014、JGJ 39-2016）及中英文专业术语。

        **任务指令**:
        对于“用户问题”，按以下步骤分析，仅输出“最终回应”：
        1. **细化中文内容**:
           - 输入是一个简短的中文查询（可能模糊，如“博物馆鸟瞰图”）。
           - 分析输入，推测用户文本细节。
           - 细化为具体、清晰的描述（50-100字）。

        2. **翻译成英文**:
           - 将细化后的中文翻译成准确的英文，应用专业术语。
           - 保持语义一致。

        **约束**:
        - 细节内容：50-100字，简洁、具体。
        - 翻译：准确、专业，避免直译，确保符合英语规范术语。
        - 如果输入为空或无效，返回：


        **用户输入**:
        {content}

        **开始分析和回应。**
    """

    try:
        # 记录 API 请求
        logging.info("发送 DeepSeek API 请求，输入: %s", content)
        response = client.chat.completions.create(
            model="deepseek-chat",  # 使用 DeepSeek 的有效模型
            messages=[
                {"role": "system", "content": "严格遵循输出格式，输出 Markdown 格式的细化中文和英文翻译。"},
                {"role": "user", "content": prompt.format(content=content)}
            ],
            max_tokens=300,
            temperature=0.3,
            timeout=30  # 设置 30 秒超时
        )
        output = response.choices[0].message.content.strip()
        print('output_deepseek======', output)



        # 解析输出
        refined_chinese = ""
        translated_english = ""
        if "细化中文内容" in output:
            refined_chinese = output.split("细化中文内容**:")[1].split("###")[0].strip()
            print('refined_chinese====', refined_chinese)
        if "翻译成英文" in output:
            translated_english = output.split("翻译成英文**:")[1].strip()
            print('translated_english====', translated_english)

        return {
            "refined_chinese": refined_chinese,
            "translated_english": translated_english
        }

    except Exception as e:
        return {
            "refined_chinese": f"API 调用失败（{str(e)}）。请稍后重试。",
            "translated_english": f"API call failed ({str(e)}). Please try again later."
        }


@app.route("/", methods=["GET", "POST"])
def index():
    image_url = None
    error = None
    refined_prompt = None

    if request.method == "POST":
        content = request.form.get("content")
        if not content:
            error = "请输入提示词。"
            return render_template("index.html", image_url=image_url, error=error, refined_prompt=refined_prompt)

        # 调用 DeepSeek API
        result = refine_and_translate_content(content)
        logging.info("细化后的中文: %s", result["refined_chinese"])
        logging.info("英文翻译: %s", result["translated_english"])
        refined_prompt = result["refined_chinese"]
        print('refined_prompt**********', refined_prompt)

        if "API 调用失败" in result["refined_chinese"]:
            error = result["refined_chinese"]
            return render_template("index.html", image_url=image_url, error=error, refined_prompt=refined_prompt)

        # 使用英文翻译构造 prompt
        full_prompt = f"{result['translated_english']} --ar 16:9 --v 6"
        print('full_prompt7777777777777', full_prompt, type(full_prompt))
        # 发送 Discord 交互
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

        print("Running version: 2025-05-10-optimized")
        print("Sending interaction payload:", json.dumps(payload, indent=2))
        response = requests.post(interactions_url, json=payload, headers=headers)
        if response.status_code != 204:  # 204 表示成功
            error = f"Failed to send interaction: {response.status_code} - {response.text}"
            print(error)
            return render_template("index.html", image_url=image_url, error=error)

        print("Interaction sent successfully, starting polling...")

        # 步骤 2：轮询获取结果
        messages_url = f"https://discord.com/api/v10/channels/{channel_id}/messages?limit=50"
        max_attempts = 60  # 最多轮询 60 次（约 5 分钟）
        attempt = 0
        last_message_id = None  # 添加 last_message_id 以跟踪新消息

        # 初始等待，确保 Midjourney 开始处理
        time.sleep(5)

        while attempt < max_attempts:
            response = requests.get(messages_url, headers=headers)
            if response.status_code != 200:
                error = f"Failed to fetch messages: {response.status_code} - {response.text}"
                print(error)
                return render_template("index.html", image_url=image_url, error=error)

            messages = response.json()
            for msg in reversed(messages):  # 从最新消息开始检查
                print(
                    f"Checking message: ID={msg['id']}, Content={msg.get('content')}, Attachments={msg.get('attachments', [])}")
                if last_message_id and msg["id"] <= last_message_id:
                    continue
                if msg.get("author", {}).get("id") != "936929561302675456":
                    continue

                # 优先处理进度消息
                if "Waiting to start" in msg.get("content", "") or any(
                        progress in msg.get("content", "") for progress in ["(0%", "(25%", "(50%", "(75%"]):
                    print(f"Progress message detected: {msg.get('content')}")
                    continue

                # 检查是否有有效的附件
                if ("attachments" in msg and
                        isinstance(msg["attachments"], list) and
                        len(msg["attachments"]) > 0 and
                        msg["attachments"][0].get("url")):
                    attachment = msg["attachments"][0]
                    if content.lower() in msg.get("content", "").lower():
                        image_url = attachment["url"]
                        print(f"Image generated successfully! URL: {image_url}")
                        return render_template("index.html", image_url=image_url, error=error)
                    else:
                        print(f"Skipping mismatched prompt: {msg.get('content')}")
                else:
                    print(f"Ignoring message without valid attachments: {msg.get('content')}")

            last_message_id = messages[0]["id"] if messages else last_message_id  # 更新最新消息 ID
            print(f"Attempt {attempt + 1}/{max_attempts}: Waiting for image generation...")
            time.sleep(5)  # 每 5 秒轮询一次
            attempt += 1

        error = "Timeout: Image generation took too long or failed. Please check Discord manually."
        return render_template("index.html", image_url=image_url, error=error)

    return render_template("index.html", image_url=image_url, error=error)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)