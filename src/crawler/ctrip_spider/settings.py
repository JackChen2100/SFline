# -*- coding: utf-8 -*-
BOT_NAME = 'ctrip_spider'
SPIDER_MODULES = ['ctrip_spider.spiders']
NEWSPIDER_MODULE = 'ctrip_spider.spiders'

ROBOTSTXT_OBEY = False

CONCURRENT_REQUESTS = 8
DOWNLOAD_DELAY = 1
# 4. 确保 Cookie 禁用
COOKIES_ENABLED = False

DEFAULT_REQUEST_HEADERS = {
  'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
  'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
  'Referer': 'https://www.ctrip.com/',
}

DOWNLOADER_MIDDLEWARES = {
   'ctrip_spider.middlewares.SeleniumMiddleware': 543,
}

ITEM_PIPELINES = {
   'ctrip_spider.pipelines.CtripMysqlPipeline': 300,
}

# --- 数据库 ---
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = 'rootroot' # <--- 修改这里
MYSQL_DB = 'ods_travel_bigdata'

LOG_LEVEL = 'WARNING'
FEED_EXPORT_ENCODING = 'utf-8'