# -*- coding: utf-8 -*-
import os

# 设置请求头，模拟浏览器
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
}

# 小说目录页URL
CATALOG_URL = 'https://m.xinqiaoxs.com/book/6588/'
# 基础域名，用于处理相对URL
BASE_DOMAIN = 'https://m.xinqiaoxs.com'

# 创建存储章节的目录
output_dir = 'chapters'
if not os.path.exists(output_dir):
    os.makedirs(output_dir)