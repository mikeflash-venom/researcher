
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
response = requests.get(f"https://discord.com/api/v10/applications/{application_id}/commands", headers=headers)
if response.status_code == 200:
    commands = response.json()
    for cmd in commands:
        if cmd["name"] == "imagine":
            print(f"Updated command_id: {cmd['id']}, version: {cmd['version']}")
else:
    print(f"Failed to fetch commands: {response.status_code} - {response.text}")