# -*- coding: utf-8 -*-
import time
from src.crawler.catalog_parser import get_chapter_links_from_catalog
from src.crawler.chapter_crawler import crawl_chapter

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