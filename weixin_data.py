import os
import time
from selenium import webdriver
from selenium.webdriver.edge.service import Service as EdgeService
from lxml import etree

# ✅ 指定 EdgeDriver 路径
driver_path = r"D:\system\msedgedriver.exe"
if not os.path.exists(driver_path):
    raise FileNotFoundError("❌ EdgeDriver 路径无效，请检查！")

# ✅ 设置 Edge 服务
service = EdgeService(executable_path=driver_path)

# ✅ 配置 Edge 浏览器选项（可选）
edge_options = webdriver.EdgeOptions()
edge_options.add_argument("--start-maximized")  # 最大化窗口
edge_options.add_argument("--disable-blink-features=AutomationControlled")  # 反爬虫伪装

# ✅ 启动浏览器
driver = webdriver.Edge(service=service, options=edge_options)

# ✅ 搜索关键词
query = "机器之心"
search_url = f"https://weixin.sogou.com/weixin?type=2&query={query}"

# ✅ 打开搜狗微信
driver.get(search_url)

# 等待页面加载
time.sleep(3)

# 点击“按时间排序”
try:
    time_sort_btn = driver.find_element("link text", "按时间排序")
    time_sort_btn.click()
    time.sleep(3)
except:
    print("⚠️ 没有找到‘按时间排序’按钮，可能页面结构变了或被封IP")

# 获取网页内容
html = etree.HTML(driver.page_source)
items = html.xpath('//ul[@class="news-list"]/li')

for i, item in enumerate(items, 1):
    title = ''.join(item.xpath('.//h3//text()')).strip()
    link = item.xpath('.//h3/a/@href')
    link = link[0] if link else "无链接"
    summary = ''.join(item.xpath('.//p[@class="txt-info"]/text()')).strip()

    print(f"[{i}] {title}")
    print(f"    链接: {link}")
    print(f"    摘要: {summary}\n")

# ✅ 退出浏览器
driver.quit()
