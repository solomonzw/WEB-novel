# -*- coding: utf-8 -*-
import re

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