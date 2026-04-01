# -*- coding: utf-8 -*-
import scrapy
import json
import re
from datetime import datetime
from ..items import SightItem, FoodItem, UserRatingItem, UserProfileItem


class CtripSpider(scrapy.Spider):
    name = 'ctrip'

    # --- 城市配置 ---
    target_cities = [
        {'id': 2, 'pinyin': 'shanghai', 'name': '上海'}, {'id': 1, 'pinyin': 'beijing', 'name': '北京'},
        {'id': 152, 'pinyin': 'guangzhou', 'name': '广州'}, {'id': 26, 'pinyin': 'shenzhen', 'name': '深圳'},
        {'id': 104, 'pinyin': 'chengdu', 'name': '成都'}, {'id': 14, 'pinyin': 'hangzhou', 'name': '杭州'},
        {'id': 158, 'pinyin': 'chongqing', 'name': '重庆'}, {'id': 7, 'pinyin': 'xian', 'name': '西安'},
        {'id': 145, 'pinyin': 'wuhan', 'name': '武汉'}, {'id': 9, 'pinyin': 'nanjing', 'name': '南京'},
        {'id': 154, 'pinyin': 'tianjin', 'name': '天津'}, {'id': 148, 'pinyin': 'changsha', 'name': '长沙'},
        {'id': 11, 'pinyin': 'suzhou', 'name': '苏州'}, {'id': 157, 'pinyin': 'zhengzhou', 'name': '郑州'},
        {'id': 5, 'pinyin': 'qingdao', 'name': '青岛'}, {'id': 10, 'pinyin': 'wuxi', 'name': '无锡'},
        {'id': 83, 'pinyin': 'ningbo', 'name': '宁波'}, {'id': 207, 'pinyin': 'foshan', 'name': '佛山'},
        {'id': 155, 'pinyin': 'shenyang', 'name': '沈阳'}, {'id': 21, 'pinyin': 'xiamen', 'name': '厦门'},
        {'id': 61, 'pinyin': 'sanya', 'name': '三亚'}, {'id': 29, 'pinyin': 'kunming', 'name': '昆明'},
        {'id': 4, 'pinyin': 'dalian', 'name': '大连'}, {'id': 27, 'pinyin': 'zhuhai', 'name': '珠海'},
        {'id': 164, 'pinyin': 'fuzhou', 'name': '福州'}, {'id': 37, 'pinyin': 'haikou', 'name': '海口'},
        {'id': 196, 'pinyin': 'hefei', 'name': '合肥'}, {'id': 151, 'pinyin': 'haerbin', 'name': '哈尔滨'},
        {'id': 128, 'pinyin': 'jinan', 'name': '济南'}, {'id': 216, 'pinyin': 'changchun', 'name': '长春'},
        {'id': 199, 'pinyin': 'shijiazhuang', 'name': '石家庄'}, {'id': 166, 'pinyin': 'nanning', 'name': '南宁'},
        {'id': 167, 'pinyin': 'taiyuan', 'name': '太原'}, {'id': 33, 'pinyin': 'guiyang', 'name': '贵阳'},
        {'id': 231, 'pinyin': 'lanzhou', 'name': '兰州'}, {'id': 156, 'pinyin': 'hohot', 'name': '呼和浩特'},
        {'id': 239, 'pinyin': 'yinchuan', 'name': '银川'}, {'id': 237, 'pinyin': 'xining', 'name': '西宁'},
        {'id': 117, 'pinyin': 'wulumuqi', 'name': '乌鲁木齐'}, {'id': 36, 'pinyin': 'lasa', 'name': '拉萨'}
    ]

    def __init__(self, mode='sight', *args, **kwargs):
        super(CtripSpider, self).__init__(*args, **kwargs)
        self.mode = mode

    def start_requests(self):
        CRAWL_PAGES = 5
        for city in self.target_cities:
            # 构造基础列表 URL
            if self.mode == 'sight':
                base_url = f"https://you.ctrip.com/sight/{city['pinyin']}{city['id']}/s0-p{{}}.html"
            elif self.mode == 'food':
                base_url = f"https://you.ctrip.com/yougourmet/restaurantlist/{city['pinyin']}{city['id']}/s0-p{{}}.html"
            else:
                continue

            for p in range(1, CRAWL_PAGES + 1):
                yield scrapy.Request(
                    url=base_url.format(p),
                    callback=self.parse_common_list,
                    meta={'city_name': city['name'], 'city_id': city['id'], 'pinyin': city['pinyin'], 'selenium': True},
                    priority=10
                )

    def parse_common_list(self, response):
        print(f"📌 [{self.mode.upper()}] 解析列表: {response.url}")

        city_pinyin = response.meta.get('pinyin')
        city_id = response.meta.get('city_id')

        try:
            json_str = response.xpath('//script[@id="__NEXT_DATA__"]/text()').get()
            if json_str:
                data = json.loads(json_str)
                target_list = self._safe_search_list(data)

                if target_list:
                    for item in target_list:
                        card = item.get('card', item)
                        sid = card.get('poiId') or card.get('businessId')
                        if not sid: continue

                        # 基础信息提取
                        name = card.get('poiName') or card.get('name')
                        score = self.safe_float(card.get('commentScore') or card.get('score'))
                        comment_count = int(card.get('commentCount', 0))

                        price = 0.0
                        is_free = 0
                        if card.get('isFree') is True or str(card.get('priceTypeDesc')) == '免费':
                            is_free = 1
                        else:
                            price = self.safe_float(
                                card.get('marketPrice') or card.get('price') or card.get('avgPrice'))

                        lat, lon = None, None
                        coord = card.get('coordinate') or card.get('googleCoord') or card.get('gaodeCoord')
                        if coord:
                            lat = coord.get('latitude') or coord.get('lat')
                            lon = coord.get('longitude') or coord.get('lon')

                        # 列表页仅做基础提取，核心数据留给详情页处理
                        addr_str = card.get(
                            'address') or f"{card.get('zoneName', '')} {card.get('distanceStr', '')}".strip()
                        cover_img = card.get('coverImageUrl') or (
                            card.get('images', [])[0] if card.get('images') else "")

                        # URL 拼接
                        detail_url = card.get('detailUrl')
                        if not detail_url:
                            cid_str = str(city_id) if str(city_id) != '0' else '2'
                            if self.mode == 'sight':
                                detail_url = f"https://you.ctrip.com/sight/{city_pinyin}{cid_str}/{sid}.html"
                            else:
                                detail_url = f"https://you.ctrip.com/yougourmet/restdetail/{city_pinyin}{cid_str}/{sid}.html"

                        # 传递给详情页的基础包
                        list_info = {
                            'name': name, 'score': score, 'comment_count': comment_count,
                            'cover_image': cover_img, 'address': addr_str,
                            'is_free': is_free, 'lat': lat, 'lon': lon,
                        }

                        yield scrapy.Request(
                            detail_url,
                            callback=self.parse_common_detail,
                            meta={**response.meta, 'item_id': str(sid), 'list_price': price, 'list_info': list_info},
                            priority=50
                        )
        except Exception as e:
            print(f"⚠️ 解析异常: {e}")

    def parse_common_detail(self, response):
        data = json.loads(response.xpath('//script[@id="__NEXT_DATA__"]/text()').get() or '{}')
        item_id = response.meta['item_id']
        city_name = response.meta['city_name']
        list_info = response.meta.get('list_info', {})

        # --- 1. 核心对象定位 ---
        # 尝试寻找 restaurantDetail (美食) 或 sightDetail (景点)
        # 使用 _find 深度搜索，防止层级变化
        main_detail = {}
        if self.mode == 'food':
            main_detail = self._find(data, ['restaurantDetail']) or {}

        # --- 2. 字段补全 (逻辑：详情页 > 列表页 > 空) ---

        # 名字
        final_name = main_detail.get('name') or list_info.get('name')

        # 价格 & 评分
        final_price = self.safe_float(main_detail.get('averagePrice') or response.meta.get('list_price'))
        final_score = self.safe_float(main_detail.get('commentScore') or list_info.get('score'))
        final_comment_count = int(main_detail.get('commentCount') or list_info.get('comment_count', 0))

        # 简介
        final_intro = main_detail.get('introduction') or self._find(data, ['introduction']) or ""
        if not final_intro:
            final_intro = "".join(response.css('.moduleContent p::text').getall()).strip()[:800]

        # 电话
        phones = main_detail.get('phones') or self._find(data, ['tel', 'phone', 'phones'])
        final_phone = phones[0] if phones and isinstance(phones, list) else (phones if isinstance(phones, str) else "")

        # 经纬度
        final_lat = list_info.get('lat')
        final_lon = list_info.get('lon')
        # 尝试从详情页更新更准的坐标
        coord = main_detail.get('gaodeCoord') or main_detail.get('googleCoord') or main_detail.get('baiduCoord')
        if coord:
            final_lat = coord.get('lat')
            final_lon = coord.get('lon')

        # --- 3. 美食特有字段 (Food Type & Dishes & Tags) ---
        final_food_type = ""
        final_dishes = ""
        final_tags = ""

        if self.mode == 'food':
            # 菜系 (cuisines)
            c_raw = main_detail.get('cuisines') or []
            final_food_type = ",".join([c.get('name') for c in c_raw if c.get('name')])

            # 特色菜 (foods) - 兼容字符串列表和对象列表
            f_raw = main_detail.get('foods') or []
            if f_raw:
                if isinstance(f_raw[0], str):
                    final_dishes = ",".join(f_raw[:8])
                elif isinstance(f_raw[0], dict):
                    final_dishes = ",".join([f.get('name') for f in f_raw[:8] if f.get('name')])

            # 标签 (tags) - 扫描全JSON
            # 策略：详情页没有 tags 字段，尝试全局搜索 featureTags 或 label，找不到就拉倒
            found_labels = self._find_all_in_list(data, ['tagNameList', 'featureTags', 'label'])
            if found_labels:
                # 混合清洗：过滤 '全部'，提取 name
                tags_list = []
                for l in found_labels:
                    if isinstance(l, dict) and l.get('name') and l.get('name') != '全部':
                        tags_list.append(l['name'])
                    elif isinstance(l, str):
                        tags_list.append(l)
                final_tags = ",".join(list(set(tags_list))[:5])

        # --- 4. Item 生成 ---
        if self.mode == 'sight':
            item = SightItem()
            item['item_type_mark'] = 'table_sight_info'
            item['item_type'] = 'sight';
            item['sight_id'] = item_id;
            item['city_name'] = city_name
            item['sight_name'] = final_name
            item['ticket_price'] = final_price
            item['is_free'] = list_info.get('is_free', 0)
            item['score'] = final_score
            item['comment_count'] = final_comment_count
            item['sight_level'] = main_detail.get('sightLevelStr', '')  # 景点等级
            item['address'] = main_detail.get('address') or list_info.get('address')
            item['intro'] = final_intro
            item['lat'] = final_lat;
            item['lon'] = final_lon
            item['open_time'] = main_detail.get('openTime') or self._find(data, ['openTime'])
            item['sight_images'] = self._get_imgs(list_info, data)
            yield item

        elif self.mode == 'food':
            item = FoodItem()
            item['item_type_mark'] = 'table_food_info'
            item['item_type'] = 'food';
            item['shop_id'] = item_id;
            item['city_name'] = city_name
            item['shop_name'] = final_name
            item['avg_price'] = final_price
            item['score'] = final_score
            item['comment_count'] = final_comment_count
            item['tags'] = final_tags
            item['food_type'] = final_food_type
            item['signature_dishes'] = final_dishes
            item['phone'] = final_phone
            item['address'] = main_detail.get('address') or list_info.get('address')
            item['open_time'] = main_detail.get('openTime') or self._find(data, ['openTime'])
            item['lat'] = final_lat;
            item['lon'] = final_lon
            item['shop_images'] = self._get_imgs(list_info, data)
            yield item

        # --- 5. 评论与用户数据提取 (修复用户数据为空的问题) ---
        # 使用 _find 强力搜索 commentList，无论它藏在哪里
        clist = self._find(data, ['commentList', 'comments']) or []

        # 打印调试日志，看看抓到了多少评论
        # print(f"🔍 [DEBUG] ID:{item_id} 找到 {len(clist)} 条评论")

        for c in clist[:10]:
            yield from self._yield_user_data(c, item_id, self.mode)

    def _get_imgs(self, list_info, data):
        imgs = []
        if list_info.get('cover_image'): imgs.append(list_info.get('cover_image'))
        detail_imgs = self._find(data, ['imageUrls', 'images']) or []
        if detail_imgs and isinstance(detail_imgs, list):
            clean_imgs = [img['url'] if isinstance(img, dict) else img for img in detail_imgs]
            imgs.extend(clean_imgs)
        return ",".join(list(set(imgs))[:5])

    def _yield_user_data(self, c_data, item_id, item_type):
        # 1. 提取用户信息
        u = c_data.get('userInfo') or {}
        uid = str(u.get('userId', ''))

        # 如果 userId 为空，尝试从 userProfile 字段找
        if not uid or uid == '0':
            u = c_data.get('userProfile') or {}
            uid = str(u.get('userId', ''))

        if not uid or uid == '0': return

        # 2. 生成 UserProfileItem
        p = UserProfileItem()
        p['item_type_mark'] = 'table_user_profile'
        p['user_id'] = uid
        p['user_nick'] = u.get('userNick', '携程用户')
        p['user_image'] = u.get('userHead', '')
        p['user_member'] = u.get('userMember', '')  # 如 "钻石贵宾"

        # 等级提取
        lvl_icon = str(u.get('levelValueIcon', ''))
        lvl_match = re.search(r'level_(\d+)', lvl_icon)
        p['user_level'] = lvl_match.group(1) if lvl_match else "0"

        g_val = u.get('gender', 0)
        p['gender'] = 'Male' if g_val == 1 else ('Female' if g_val == 2 else 'Unknown')
        yield p

        # 3. 生成 UserRatingItem
        r = UserRatingItem()
        r['item_type_mark'] = 'table_user_rating'
        r['user_id'] = uid
        r['item_id'] = str(item_id)
        r['item_type'] = item_type
        r['rating'] = self.safe_float(c_data.get('score', 0))
        r['comment_text'] = c_data.get('content', '')[:1500]
        r['publish_time'] = self._parse_date(c_data.get('publishTime'))

        # 评论图片
        img_urls = [i.get('imageSrcUrl', '') for i in c_data.get('images', [])]
        r['image_urls'] = ",".join(img_urls[:5])
        yield r

    def _parse_date(self, date_str):
        try:
            if not date_str: return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            match = re.search(r'Date\((\d+)', str(date_str))
            if match: return datetime.fromtimestamp(int(match.group(1)) / 1000).strftime('%Y-%m-%d %H:%M:%S')
            return str(date_str)
        except:
            return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    def safe_float(self, v):
        try:
            return float(v) if v else 0.0
        except:
            return 0.0

    def _find(self, data, keys):
        if isinstance(data, dict):
            for k in keys:
                if k in data and data[k] is not None: return data[k]
            for v in data.values():
                res = self._find(v, keys)
                if res: return res
        return None

    def _find_all_in_list(self, data, keys):
        res = self._find(data, keys)
        if res and isinstance(res, list): return res
        return None

    def _safe_search_list(self, data):
        stack = [data];
        count = 0
        while stack and count < 10000:
            count += 1;
            curr = stack.pop()
            if isinstance(curr, dict):
                for v in curr.values():
                    if isinstance(v, (dict, list)): stack.append(v)
            elif isinstance(curr, list):
                if curr and isinstance(curr[0], dict):
                    if 'card' in curr[0] or 'poiId' in curr[0] or 'businessId' in curr[0]: return curr
                for i in curr:
                    if isinstance(i, (dict, list)): stack.append(i)
        return None