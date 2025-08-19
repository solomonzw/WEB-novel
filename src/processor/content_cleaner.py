# -*- coding: utf-8 -*-
import re
from bs4 import BeautifulSoup

def clean_content(content):
    """删除HTML标签和广告文本，同时保留原始段落格式"""
    # 删除广告文本
    cleaned = re.sub(r'喜欢重回.*?\(m\.xinqiaoxs\.com\).*?', '', content)
    # 删除分页提示
    cleaned = re.sub(r'这章没有结束，请点击下一页继续阅读！', '', cleaned)
    # 删除用户提到的特定广告文本
    cleaned = re.sub(r'小主，这个章节后面还有哦，请点击下一页继续阅读，后面更精彩！\s+重回我爸当校草那几年新桥小说网更新速度全网最快。', '', cleaned)
    # 额外删除剩余的广告文本
    cleaned = re.sub(r'重回我爸当校草那几年新桥小说网更新速度全网最快\.', '', cleaned)
    # 删除新的广告文本1
    cleaned = re.sub(r'本小章还未完，请点击下一页继续阅读后面精彩内容！', '', cleaned)
    # 删除新的广告文本2（确保完全匹配）
    cleaned = re.sub(r'重回我爸当校草那几年新桥小说网更新速度全网最快。', '', cleaned)
    # 删除其他可能的广告文本
    cleaned = re.sub(r'晋江文学城独家发表', '', cleaned)
    
    # 使用BeautifulSoup解析HTML并提取纯文本内容，保留段落格式
    soup = BeautifulSoup(cleaned, 'html.parser')
    
    # 提取所有文本，保留原始格式
    text = soup.get_text(separator='\n', strip=False)
    # 清理多余的空行
    text = '\n'.join([line for line in text.split('\n') if line.strip()])
    
    return text