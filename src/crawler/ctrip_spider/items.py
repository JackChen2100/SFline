import scrapy

class FoodItem(scrapy.Item):
    item_type_mark = scrapy.Field()
    shop_id = scrapy.Field()
    shop_name = scrapy.Field()
    item_type = scrapy.Field()
    city_name = scrapy.Field()
    avg_price = scrapy.Field()
    score = scrapy.Field()
    comment_count = scrapy.Field() # 新增
    food_type = scrapy.Field()
    tags = scrapy.Field()
    signature_dishes = scrapy.Field()
    address = scrapy.Field()
    phone = scrapy.Field()
    open_time = scrapy.Field()
    lat = scrapy.Field()
    lon = scrapy.Field()
    shop_images = scrapy.Field()

class SightItem(scrapy.Item):
    item_type_mark = scrapy.Field()
    sight_id = scrapy.Field()
    sight_name = scrapy.Field()
    item_type = scrapy.Field()
    city_name = scrapy.Field()
    is_free = scrapy.Field()
    ticket_price = scrapy.Field()
    score = scrapy.Field()
    comment_count = scrapy.Field()
    sight_level = scrapy.Field() # 新增
    address = scrapy.Field()
    open_time = scrapy.Field()
    lat = scrapy.Field() # 新增
    lon = scrapy.Field() # 新增
    intro = scrapy.Field()
    sight_images = scrapy.Field()

class UserProfileItem(scrapy.Item):
    item_type_mark = scrapy.Field()
    user_id = scrapy.Field()
    user_nick = scrapy.Field()
    user_member = scrapy.Field()
    user_image = scrapy.Field()
    user_level = scrapy.Field()
    gender = scrapy.Field() # 新增

class UserRatingItem(scrapy.Item):
    item_type_mark = scrapy.Field()
    user_id = scrapy.Field()
    item_id = scrapy.Field()
    item_type = scrapy.Field()
    rating = scrapy.Field()
    comment_text = scrapy.Field()
    image_urls = scrapy.Field()
    publish_time = scrapy.Field()