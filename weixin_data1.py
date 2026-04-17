import requests
from lxml import etree
import time
import re

# 历史消息首页链接（机器之心）
url = "https://mp.weixin.qq.com/mp/profile_ext?action=home&__biz=MzA3MzI4MjgzMw==&scene=126#wechat_redirect"

# 设置浏览器 User-Agent 和 Cookie（非常关键）
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Cookie": "Cookie"  # 必须从浏览器复制完整 Cookie
}

# 请求页面
resp = requests.get(url, headers=headers)
html = etree.HTML(resp.text)

# 提取文章信息
titles = html.xpath('//div[@class="weui_media_box appmsg"]/div/h4/text()')
links = html.xpath('//div[@class="weui_media_box appmsg"]//a/@hrefs')

# 打印文章列表
for title, link in zip(titles, links):
    print(title.strip(), "\n", "https://mp.weixin.qq.com" + link, "\n")

