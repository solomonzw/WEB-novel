# -*- coding: utf-8 -*-
import requests
from bs4 import BeautifulSoup
import re
import time
import os
from urllib.parse import urljoin
from src.utils.config import headers, BASE_DOMAIN, output_dir
from src.processor.content_cleaner import clean_content

def crawl_chapter(url, chapter_id, chapter_title):
    """爬取单个章节，包括处理章节分页的情况"""
    try:
        print(f'正在请求章节URL: {url}')
        
        # 初始化章节内容
        full_chapter_content = []
        current_url = url
        visited_urls = set()  # 用于检测循环
        page_count = 0
        max_pages_per_chapter = 50  # 防止无限循环
        
        # 使用传入的章节标题
        print(f'提取到章节标题: {chapter_title}')
        
        # 开始循环爬取章节的所有页面
        while current_url and page_count < max_pages_per_chapter:
            if current_url in visited_urls:
                print(f'检测到循环URL: {current_url}，停止爬取该章节')
                break
            
            visited_urls.add(current_url)
            print(f'正在请求章节页面 {page_count + 1}: {current_url}')
            
            # 发送请求
            response = requests.get(current_url, headers=headers, timeout=10)
            response.raise_for_status()
            html = response.text
            print(f'成功获取HTML内容，长度: {len(html)}字符')
            
            # 解析HTML
            soup = BeautifulSoup(html, 'html.parser')
            
            # 获取正文内容
            content_div = None
            
            # 尝试多种可能的内容容器
            possible_containers = [
                soup.find('div', class_='content'),
                soup.find('div', id='content'),
                soup.find('div', class_=re.compile(r'content|article|text')),
                soup.find('div', style=re.compile(r'line-height'))
            ]
            
            for container in possible_containers:
                if container:
                    # 检查是否包含足够的文本内容
                    if len(container.get_text()) > 100:
                        content_div = container
                        break
            
            if content_div:
                print(f'找到内容容器，包含文本长度: {len(content_div.get_text())}字符')
                # 清洗内容
                cleaned_content = clean_content(str(content_div))
                print(f'清洗后内容长度: {len(cleaned_content)}字符')
                
                # 添加到完整章节内容
                full_chapter_content.append(cleaned_content)
            else:
                print('未找到正文内容')
                
            # 查找下一页链接
            next_page_url = None
            next_page_found = False
            
            # 尝试多种方式查找下一页链接
            pagination_containers = [
                soup.find('div', class_=re.compile(r'page|pagination|nextprev')),
                soup.find('div', id=re.compile(r'page|pagination|nextprev')),
                soup.find('div', style=re.compile(r'text-align:center'))  # 常见的分页居中样式
            ]
            
            # 先检查所有可能的分页容器
            for container in pagination_containers:
                if container:
                    # 查找所有链接
                    for link in container.find_all('a', href=True):
                        link_text = link.text.strip().lower()
                        href = link.get('href')
                        
                        # 判断是否是下一页链接
                        if '下一页' in link_text or 'next' in link_text or link_text == '>' or link_text == '→':
                            # 判断是否是章节内分页还是下一章
                            href_lower = href.lower()
                            
                            # 如果链接文本包含"下一章"或者链接指向新的章节ID，则表示是下一章
                            if '下一章' in link_text or 'nextchapter' in href_lower:
                                print('找到下一章链接，当前章节爬取完成')
                                current_url = None  # 结束当前章节爬取
                                next_page_found = True
                                break
                            
                            # 否则认为是章节内分页
                            next_page_url = urljoin(BASE_DOMAIN, href)
                            print(f'找到章节内分页链接: {next_page_url}')
                            next_page_found = True
                            break
                
                if next_page_found:
                    break
            
            # 如果在分页容器中没有找到，就查找整个页面
            if not next_page_found:
                for link in soup.find_all('a', href=True):
                    link_text = link.text.strip().lower()
                    href = link.get('href')
                    
                    if '下一页' in link_text or 'next' in link_text or link_text == '>' or link_text == '→':
                        # 检查是否是下一章
                        if '下一章' in link_text or 'nextchapter' in href.lower():
                            print('找到下一章链接，当前章节爬取完成')
                            current_url = None
                            break
                        
                        next_page_url = urljoin(BASE_DOMAIN, href)
                        print(f'找到章节内分页链接: {next_page_url}')
                        break
            
            # 更新当前URL为下一页URL
            current_url = next_page_url
            page_count += 1
            
            # 添加延迟
            time.sleep(0.5)
        
        # 将完整章节内容写入文件
        if full_chapter_content:
            # 清理标题中的特殊字符，确保文件名合法
            safe_title = re.sub(r'[\\/:*?"<>|]', '_', chapter_title)
            # 文件名使用chapter_加上目录标题
            file_name = f'chapter_{safe_title}.txt'
            file_path = os.path.join(output_dir, file_name)
            
            # 合并所有页面的内容
            merged_content = '\n\n'.join(full_chapter_content)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f'{chapter_title}\n\n{merged_content}')
            
            print(f'已保存完整章节 {chapter_id} ({chapter_title}) 到 {file_path}')
            print(f'章节总页数: {page_count}页，总内容长度: {len(merged_content)}字符')
            return True
        else:
            print('章节内容为空')
            return False
        
    except requests.exceptions.RequestException as e:
        print(f'请求错误: {e}')
        # 记录错误信息到文件
        error_file = os.path.join(output_dir, 'error_log.txt')
        with open(error_file, 'a', encoding='utf-8') as f:
            f.write(f'URL: {url}\n请求错误: {str(e)}\n时间: {time.strftime("%Y-%m-%d %H:%M:%S")}\n{"-"*50}\n')
        # 重试机制
        time.sleep(3)
        try:
            print('尝试重新请求...')
            return crawl_chapter(url, chapter_id, chapter_title)
        except:
            print('重试失败')
            return False
    except Exception as e:
        print(f'解析错误: {e}')
        # 记录错误信息到文件
        error_file = os.path.join(output_dir, 'error_log.txt')
        with open(error_file, 'a', encoding='utf-8') as f:
            f.write(f'URL: {url}\n解析错误: {str(e)}\n时间: {time.strftime("%Y-%m-%d %H:%M:%S")}\n{"-"*50}\n')
        return False