# -*- coding: utf-8 -*-
import time
import random
from scrapy.http import HtmlResponse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException


class SeleniumMiddleware:
    def __init__(self):
        options = Options()

        # 1. 核心防检测配置 (移除自动化特征)
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        # 2. 伪装 User-Agent
        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

        # 3. 性能优化 (不加载图片)
        options.add_argument("blink-settings=imagesEnabled=false")
        options.add_argument("--start-maximized")

        try:
            self.driver = webdriver.Chrome(options=options)

            # 4. [关键] CDP 命令深度抹除 webdriver 属性
            self.driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
                "source": """
                    Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
                    window.navigator.chrome = { runtime: {} };
                """
            })
            self.driver.set_page_load_timeout(30)
            print("✅ 浏览器启动成功 (无代理模式)")

        except Exception as e:
            print(f"❌ 浏览器驱动初始化失败: {e}")
            raise e

    def process_request(self, request, spider):
        if not request.meta.get('selenium'):
            return None

        try:
            self.driver.get(request.url)

            # ==========================================
            # A. 登录拦截检测
            # ==========================================
            if "passport.ctrip.com" in self.driver.current_url:
                print("\n" + "=" * 60)
                print("🚨 触发强制登录！请在 60秒 内扫码登录...")
                print("=" * 60 + "\n")
                for i in range(60):
                    time.sleep(1)
                    if "passport.ctrip.com" not in self.driver.current_url:
                        print("✅ 登录成功！继续执行...")
                        time.sleep(2)
                        break

            # ==========================================
            # B. 智能数据检测 & 软封禁对抗
            # ==========================================
            data_loaded = False
            for i in range(3):  # 给3次机会
                page_source = self.driver.page_source

                has_data = "__NEXT_DATA__" in page_source
                has_captcha = ("滑块" in page_source or "验证" in page_source) and not has_data

                if has_data:
                    data_loaded = True
                    break

                elif has_captcha:
                    print(f"\n⚠️ [第{i + 1}次] 检测到滑块！脚本暂停 15秒，请手动滑动！")
                    time.sleep(15)

                else:
                    print(f"\n⚠️ [第{i + 1}次] 页面空白 (软封禁)，等待刷新...")
                    time.sleep(random.uniform(2, 4))
                    self.driver.refresh()
                    time.sleep(5)

            if not data_loaded:
                print("❌ 多次刷新仍无数据，请切换手机飞行模式换IP！")

            # ==========================================
            # C. 模拟滚动
            # ==========================================
            if 'restaurantlist' in request.url or 'sight' in request.url:
                for _ in range(random.randint(1, 2)):
                    self.driver.execute_script(f"window.scrollBy(0, {random.randint(300, 700)});")
                    time.sleep(0.5)

            return HtmlResponse(
                url=self.driver.current_url,
                body=self.driver.page_source.encode('utf-8'),
                encoding='utf-8',
                request=request
            )

        except TimeoutException:
            spider.logger.warning(f"⚠️ 页面加载超时: {request.url}")
            return HtmlResponse(url=request.url, status=200, body=self.driver.page_source.encode('utf-8'),
                                request=request)
        except Exception as e:
            spider.logger.error(f"❌ Selenium 异常: {e}")
            return HtmlResponse(url=request.url, status=500, request=request)

    def __del__(self):
        if hasattr(self, 'driver'):
            try:
                self.driver.quit()
            except:
                pass