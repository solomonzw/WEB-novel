# -*- coding: utf-8 -*-
import requests
from bs4 import BeautifulSoup
import re
import time
from urllib.parse import urljoin
from src.utils.config import headers, CATALOG_URL, BASE_DOMAIN, output_dir
from src.utils.helpers import extract_chapter_info

def get_chapter_links_from_catalog():
    """从目录页获取所有章节链接"""
    try:
        print(f'正在请求目录页URL: {CATALOG_URL}')
        response = requests.get(CATALOG_URL, headers=headers, timeout=10)
        response.raise_for_status()
        html = response.text
        soup = BeautifulSoup(html, 'html.parser')
        
        # 查找所有章节链接
        chapter_links = []
        
        # 尝试从目录页中提取所有章节链接
        # 首先查找包含章节链接的容器
        catalog_container = soup.find('div', class_=re.compile(r'catalog|list|chapter'))
        if not catalog_container:
            # 如果没找到特定的容器，就查找整个页面中的链接
            catalog_container = soup
        
        # 查找所有指向章节的链接
        for link in catalog_container.find_all('a', href=re.compile(r'/book/\d+/\d+\.html')):
            href = link.get('href')
            text = link.text.strip()
            
            # 构建完整的URL
            full_url = urljoin(BASE_DOMAIN, href)
            
            # 提取章节ID
            chapter_id = extract_chapter_info(full_url)
            
            # 添加到章节链接列表
            chapter_links.append((full_url, chapter_id, text))
        
        # 如果没有找到足够的链接，尝试另一种方式
        if len(chapter_links) < 10:
            print('未找到足够的章节链接，尝试另一种方式...')
            # 查找所有可能的章节链接，包括页码链接
            for link in soup.find_all('a', href=True):
                href = link.get('href')
                text = link.text.strip()
                
                # 检查是否是章节链接
                if re.match(r'/book/\d+/\d+\.html', href) or (text.isdigit() and int(text) > 0 and int(text) < 1000):
                    full_url = urljoin(BASE_DOMAIN, href)
                    chapter_id = extract_chapter_info(full_url)
                    chapter_links.append((full_url, chapter_id, text))
        
        # 去重并按照章节ID排序
        chapter_links = list(set(chapter_links))
        chapter_links.sort(key=lambda x: x[1])  # 按章节ID排序
        
        print(f'成功提取 {len(chapter_links)} 个章节链接')
        return chapter_links
        
    except Exception as e:
        print(f'获取章节列表失败: {e}')
        # 记录错误信息
        error_file = os.path.join(output_dir, 'error_log.txt')
        with open(error_file, 'a', encoding='utf-8') as f:
            f.write(f'目录页URL: {CATALOG_URL}\n错误: {str(e)}\n时间: {time.strftime("%Y-%m-%d %H:%M:%S")}\n{"-"*50}\n')
        return []