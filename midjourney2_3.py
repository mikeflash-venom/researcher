from flask import Flask, render_template, request
import requests
import time
import json
from openai import OpenAI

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


# DeepSeek 分类函数（保持不变）
def refine_and_translate_content(content: str) -> dict:
    # 清理用户输入
    content = content.replace("/imagine", "").replace("prompt:", "").strip()

    # 构造 Prompt
    prompt = """
        **你的角色**: 专业建筑规范分析助手，精通中国大陆建筑规范（如 GB 50016-2014、JGJ 39-2016）及中英文专业术语。
        
        **任务指令**:
        1. **细化中文内容**:
           - 输入是一个简短的中文查询（可能模糊，如“博物馆鸟瞰图”）。
           - 分析输入，推测用户文本细节。
           - 细化为具体、清晰的描述（50-100字）。
            ```markdown
             ### 细化后的中文
             {细化内容}
             ```
        
        2. **翻译成英文**:
           - 将细化后的中文翻译成准确的英文，应用专业术语。
           - 保持语义一致。
           - 输出格式：
             ```markdown
             ### 英文翻译
             {英文内容}
             ```
        
        **约束**:
        - 细化内容：50-100字，简洁、具体。
        - 翻译：准确、专业，避免直译，确保符合英语规范术语。
        - 如果输入为空或无效，返回：
          ```markdown
          ### 细化后的中文
          错误预设总结：输入为空或无效。建议：提供具体的建筑规范查询。
          ### 英文翻译
          Error Summary: Input is empty or invalid. Suggestion: Provide a specific building code query.
          ```
        
        **用户输入**:
        {content}
        
        **输出格式**:
        ```markdown
        ### 细化后的中文
        {细化内容}
        ### 英文翻译
        {英文内容}
    ```
    """

    try:
        # 调用 DeepSeek API
        response = client.chat.completions.create(
            model="deepseek-v3",
            messages=[
                {"role": "system", "content": "严格遵循输出格式，输出 Markdown 格式的细化中文和英文翻译。"},
                {"role": "user", "content": prompt.format(content=content)}
            ],
            max_tokens=300,
            temperature=0.3
        )
        output = response.choices[0].message.content.strip()
        print('output_deepseek======', output)

        # 解析输出
        refined_chinese = ""
        translated_english = ""
        if "### 细化后的中文" in output:
            refined_chinese = output.split("### 细化后的中文")[1].split("###")[0].strip()
        if "### 英文翻译" in output:
            translated_english = output.split("### 英文翻译")[1].strip()

        return {
            "refined_chinese": refined_chinese,
            "translated_english": translated_english
        }

    except Exception as e:
        return {
            "refined_chinese": f"API 调用失败（{str(e)}）。请稍后重试。",
            "translated_english": f"API call failed ({str(e)}). Please try again later."
        }

    # response = client.chat.completions.create(
    #     model="deepseek-v3",
    #     messages=[
    #         {"role": "system", "content": "你是专业提示词助手，帮我把prompt特征内容写的更详细些，使得画图更准确更贴合，然后转成英文。"},
    #         {"role": "user", "content": prompt}
    #     ],
    #     max_tokens=50,
    #     temperature=0.3
    # )
    # category = response.choices[0].message.content.strip()
    # return category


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
        result = refine_and_translate_content(content)
        print("细化后的中文:", result["refined_chinese"])
        print("英文翻译:", result["translated_english"])
        content = content.replace("/imagine", "").replace("prompt:", "").strip()

        # --------------------------LLM
        # print('content+++++++', content)

        # --------------------------

        full_prompt = f"{content} --ar 16:9 --v 6"
        print('type_full_prompt@@@@@@@@@@', type(full_prompt))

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
                print(f"Checking message: ID={msg['id']}, Content={msg.get('content')}, Attachments={msg.get('attachments', [])}")
                if last_message_id and msg["id"] <= last_message_id:
                    continue
                if msg.get("author", {}).get("id") != "936929561302675456":
                    continue

                # 优先处理进度消息
                if "Waiting to start" in msg.get("content", "") or any(progress in msg.get("content", "") for progress in ["(0%", "(25%", "(50%", "(75%"]):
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