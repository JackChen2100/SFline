# -*- coding: utf-8 -*-
import pymysql
from .items import SightItem, FoodItem, UserRatingItem, UserProfileItem

class CtripMysqlPipeline:
    def open_spider(self, spider):
        # 从 settings.py 获取数据库配置
        self.conn = pymysql.connect(
            host=spider.settings.get('MYSQL_HOST', 'localhost'),
            port=spider.settings.get('MYSQL_PORT', 3306),
            user=spider.settings.get('MYSQL_USER', 'root'),
            password=spider.settings.get('MYSQL_PASSWORD', 'rootroot'),
            db=spider.settings.get('MYSQL_DB', 'ods_travel_bigdata'),
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True  # 自动提交事务
        )
        self.cursor = self.conn.cursor()
        spider.logger.info("✅ MySQL 数据库连接成功！")

    def close_spider(self, spider):
        if self.conn:
            self.conn.close()
            spider.logger.info("🛑 MySQL 数据库连接已关闭。")

    def process_item(self, item, spider):
        try:
            # ===================================================
            # 1. 景点表 (ods_ctrip_sight_info)
            # ===================================================
            if isinstance(item, SightItem):
                sql = """
                    INSERT IGNORE INTO ods_ctrip_sight_info 
                    (sight_id, sight_name, item_type, city_name, is_free, ticket_price, 
                     score, comment_count, sight_level, address, open_time, 
                     lat, lon, intro, sight_images)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                params = (
                    item.get('sight_id'),
                    item.get('sight_name'),
                    item.get('item_type'),
                    item.get('city_name'),
                    item.get('is_free'),
                    item.get('ticket_price'),
                    item.get('score'),
                    item.get('comment_count'),
                    item.get('sight_level'),
                    item.get('address'),
                    item.get('open_time'),
                    item.get('lat'),
                    item.get('lon'),
                    item.get('intro'),
                    item.get('sight_images')
                )
                self.cursor.execute(sql, params)

            # ===================================================
            # 2. 美食表 (ods_ctrip_food_info)
            # ===================================================
            elif isinstance(item, FoodItem):
                sql = """
                    INSERT IGNORE INTO ods_ctrip_food_info 
                    (shop_id, shop_name, item_type, city_name, avg_price, score, comment_count,
                     food_type, tags, signature_dishes, address, phone, open_time, 
                     lat, lon, shop_images)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                params = (
                    item.get('shop_id'),
                    item.get('shop_name'),
                    item.get('item_type'),
                    item.get('city_name'),
                    item.get('avg_price'),
                    item.get('score'),
                    item.get('comment_count'),
                    item.get('food_type'),
                    item.get('tags'),
                    item.get('signature_dishes'),
                    item.get('address'),
                    item.get('phone'),
                    item.get('open_time'),
                    item.get('lat'),
                    item.get('lon'),
                    item.get('shop_images')
                )
                self.cursor.execute(sql, params)

            # ===================================================
            # 3. 用户行为/评论表 (ods_ctrip_user_rating)
            # ===================================================
            elif isinstance(item, UserRatingItem):
                # 评论不需要去重(允许用户发多条)，或者根据需求改用 INSERT IGNORE
                sql = """
                    INSERT INTO ods_ctrip_user_rating 
                    (user_id, item_id, item_type, rating, comment_text, image_urls, publish_time) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                params = (
                    item.get('user_id'),
                    item.get('item_id'),
                    item.get('item_type'),
                    item.get('rating'),
                    item.get('comment_text'),
                    item.get('image_urls'),
                    item.get('publish_time')
                )
                self.cursor.execute(sql, params)

            # ===================================================
            # 4. 用户画像表 (ods_ctrip_user_profile)
            # ===================================================
            elif isinstance(item, UserProfileItem):
                sql = """
                    INSERT IGNORE INTO ods_ctrip_user_profile 
                    (user_id, user_nick, user_member, user_image, user_level, gender) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                """
                params = (
                    item.get('user_id'),
                    item.get('user_nick'),
                    item.get('user_member'),
                    item.get('user_image'),
                    item.get('user_level'),
                    item.get('gender')
                )
                self.cursor.execute(sql, params)

        except Exception as e:
            # 记录错误但不中断爬虫，方便后续排查
            spider.logger.error(f"❌ 数据入库异常: {e} | Data: {item}")

        return item