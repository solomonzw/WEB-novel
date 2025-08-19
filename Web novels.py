# -*- coding: utf-8 -*-
import requests
from bs4 import BeautifulSoup
import re
import time
import os
from urllib.parse import urljoin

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


def extract_chapter_info(url):
    """从URL中提取章节号和标题"""
    # 从URL中提取章节ID
    url_match = re.search(r'/book/\d+/([^/]+)\.html', url)
    if url_match:
        url_part = url_match.group(1)
        # 返回URL部分作为ID，便于排序
        return url_part
    
    # 返回默认值
    return 'unknown'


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
            return crawl_chapter(url, chapter_id)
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


def main():
    print('开始爬取小说《重回我爸当校草那几年》')
    
    # 从目录页获取所有章节链接
    chapter_links = get_chapter_links_from_catalog()
    
    if not chapter_links:
        print('无法获取章节列表，程序终止')
        return
    
    # 开始爬取每个章节
    success_count = 0
    fail_count = 0
    
    for i, (url, chapter_id, chapter_title) in enumerate(chapter_links, 1):
        print(f'\n=== 第{i}/{len(chapter_links)}章 ===')
        # 将章节标题传递给crawl_chapter函数
        result = crawl_chapter(url, chapter_id, chapter_title)
        
        if result:
            success_count += 1
        else:
            fail_count += 1
        
        # 添加延迟，避免被封
        time.sleep(1)
        
        # 可以设置一个上限，避免爬取太多章节
        # if i >= 5:  # 仅测试前5章
        #     break
    
    print(f'\n爬取完成！')
    print(f'成功爬取: {success_count} 章')
    print(f'爬取失败: {fail_count} 章')
    print(f'总章节数: {len(chapter_links)} 章')


if __name__ == '__main__':
    main()
