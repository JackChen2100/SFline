import sys
import os
from scrapy.cmdline import execute


def start_spider():
    # 获取当前脚本所在目录，确保 Scrapy 能找到 settings
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))

    print("=" * 40)
    print("🚀 携程大数据爬虫启动器 (Ctrip Spider)")
    print("=" * 40)
    print("1. 爬取 [景点] 数据 (Sight) -> ods_ctrip_sight_info")
    print("2. 爬取 [美食] 数据 (Food)  -> ods_ctrip_food_info")
    print("0. 退出")
    print("-" * 40)

    choice = input("👉 请输入任务编号 (1/2/0): ").strip()

    if choice == '1':
        print("\n正在启动 [景点] 爬虫 (好评优先排序)...")
        # 相当于命令行执行: scrapy crawl ctrip -a mode=sight
        execute(["scrapy", "crawl", "ctrip", "-a", "mode=sight"])

    elif choice == '2':
        print("\n正在启动 [美食] 爬虫 (含特色菜/菜系)...")
        # 相当于命令行执行: scrapy crawl ctrip -a mode=food
        execute(["scrapy", "crawl", "ctrip", "-a", "mode=food"])

    elif choice == '0':
        print("👋 已退出")
        sys.exit(0)

    else:
        print("❌ 输入无效，请重新运行。")


if __name__ == '__main__':
    start_spider()