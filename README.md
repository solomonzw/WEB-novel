# 小说爬虫项目

这是一个用于爬取网络小说的Python项目，采用模块化结构设计。

## 项目结构

```
.\
├── src\
│   ├── __init__.py
│   ├── main.py              # 主程序入口
│   ├── crawler\
│   │   ├── __init__.py
│   │   ├── chapter_crawler.py  # 章节爬取功能
│   │   └── catalog_parser.py   # 目录解析功能
│   ├── processor\
│   │   ├── __init__.py
│   │   └── content_cleaner.py  # 内容清洗功能
│   └── utils\
│       ├── __init__.py
│       ├── config.py       # 配置信息
│       └── helpers.py      # 辅助函数
├── chapters\               # 存储章节的目录
└── README.md               # 项目说明文档
```

## 功能介绍

- **目录解析**: 从小说网站的目录页提取所有章节链接
- **章节爬取**: 爬取每个章节的内容，支持处理分页章节
- **内容清洗**: 去除HTML标签和广告文本，保留原始段落格式
- **文件保存**: 将爬取的章节内容保存为TXT文件

## 依赖项

- requests: 用于发送HTTP请求
- beautifulsoup4: 用于解析HTML

## 使用方法

1. 安装依赖
```bash
pip install requests beautifulsoup4
```

2. 运行主程序
```bash
python src\main.py
```

## 配置说明

所有配置都在 `src/utils/config.py` 文件中，包括：
- 请求头设置
- 小说目录页URL
- 基础域名
- 输出目录设置

## 注意事项
- 为避免对网站服务器造成过大压力，程序中添加了延迟
- 爬取过程中可能会遇到网络问题，程序有简单的错误处理和重试机制
- 请遵守网站的robots.txt规则，合理使用爬虫
","}}}