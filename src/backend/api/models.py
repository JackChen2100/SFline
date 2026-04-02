from django.db import models
from django.contrib.auth.models import AbstractUser

# ==========================================
# 1. 扩展用户模型 (B端/C端通用)
# ==========================================
# 注意：需要在 settings.py 中配置 AUTH_USER_MODEL = 'api.User' 才能生效
# 但为了简化迁移，我们暂时使用 Django 内置 User，这里仅作展示或后续扩展
# 如果要扩展，需要删库重来，风险较大。
# 建议：暂时使用 Django 默认 User，通过 Profile 扩展。

# ==========================================
# 2. 核心业务模型 (Managed = True)
# ==========================================

class Review(models.Model):
    """
    用户评论表 (新业务表)
    """
    user_id = models.CharField(max_length=50, verbose_name="用户ID") # 对应大数据里的 user_id
    item_id = models.CharField(max_length=50, verbose_name="物品ID")
    item_type = models.CharField(max_length=20, choices=(('sight', '景点'), ('food', '美食')), verbose_name="类型")
    content = models.TextField(verbose_name="评论内容")
    rating = models.FloatField(default=5.0, verbose_name="评分")
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        verbose_name = "评论管理"
        verbose_name_plural = verbose_name
        db_table = "biz_review"

class Favorite(models.Model):
    """
    用户收藏表 (新业务表)
    """
    user_id = models.CharField(max_length=50, verbose_name="用户ID")
    item_id = models.CharField(max_length=50, verbose_name="物品ID")
    item_type = models.CharField(max_length=20, verbose_name="类型")
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="收藏时间")

    class Meta:
        verbose_name = "收藏管理"
        verbose_name_plural = verbose_name
        db_table = "biz_favorite"
        unique_together = ('user_id', 'item_id', 'item_type')

# ==========================================
# 3. 大数据 ADS 模型 (Managed = False)
# ==========================================

class AdsItemInfo(models.Model):
    item_id = models.CharField(primary_key=True, max_length=50, verbose_name="ID")
    item_type = models.CharField(max_length=20, verbose_name="类型")
    name = models.CharField(max_length=255, blank=True, null=True, verbose_name="名称")
    city_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="城市")
    score = models.FloatField(blank=True, null=True, verbose_name="评分")
    comment_count = models.IntegerField(blank=True, null=True, verbose_name="评论数")
    price = models.FloatField(blank=True, null=True, verbose_name="价格")
    address = models.CharField(max_length=500, blank=True, null=True, verbose_name="地址")
    main_image = models.CharField(max_length=500, blank=True, null=True, verbose_name="主图")
    images = models.TextField(blank=True, null=True, verbose_name="图片集")
    lat = models.FloatField(blank=True, null=True, verbose_name="纬度")
    lon = models.FloatField(blank=True, null=True, verbose_name="经度")
    intro = models.TextField(blank=True, null=True, verbose_name="简介")
    open_time = models.CharField(max_length=500, blank=True, null=True, verbose_name="开放时间")
    signature_dishes = models.TextField(blank=True, null=True, verbose_name="招牌菜")
    tags = models.CharField(max_length=255, blank=True, null=True, verbose_name="标签")

    class Meta:
        managed = False
        db_table = 'ads_item_info'
        unique_together = (('item_id', 'item_type'),)
        verbose_name = "全量物品库"
        verbose_name_plural = verbose_name

class AdsPopularSights(models.Model):
    sight_id = models.CharField(primary_key=True, max_length=50, verbose_name="景点ID")
    sight_name = models.CharField(max_length=255, blank=True, null=True, verbose_name="景点名称")
    score = models.FloatField(blank=True, null=True, verbose_name="评分")
    comment_count = models.IntegerField(blank=True, null=True, verbose_name="评论数")
    main_image = models.CharField(max_length=500, blank=True, null=True, verbose_name="主图")

    class Meta:
        managed = False
        db_table = 'ads_popular_sights'
        verbose_name = "热门景点榜单"
        verbose_name_plural = verbose_name

class AdsPopularFoods(models.Model):
    shop_id = models.CharField(primary_key=True, max_length=50, verbose_name="店铺ID")
    shop_name = models.CharField(max_length=255, blank=True, null=True, verbose_name="店铺名称")
    score = models.FloatField(blank=True, null=True, verbose_name="评分")
    comment_count = models.IntegerField(blank=True, null=True, verbose_name="评论数")
    main_image = models.CharField(max_length=500, blank=True, null=True, verbose_name="主图")
    avg_price = models.FloatField(blank=True, null=True, verbose_name="人均价格")
    food_type = models.CharField(max_length=255, blank=True, null=True, verbose_name="菜系")

    class Meta:
        managed = False
        db_table = 'ads_popular_foods'
        verbose_name = "热门美食榜单"
        verbose_name_plural = verbose_name

class AdsSightFoodMapping(models.Model):
    sight_id = models.CharField(primary_key=True, max_length=50, verbose_name="景点ID")
    sight_name = models.CharField(max_length=255, blank=True, null=True, verbose_name="景点名称")
    nearby_food_json = models.JSONField(blank=True, null=True, verbose_name="周边美食数据")
    update_time = models.DateTimeField(blank=True, null=True, verbose_name="更新时间")

    class Meta:
        managed = False
        db_table = 'ads_sight_food_mapping'
        verbose_name = "LBS 空间映射"
        verbose_name_plural = verbose_name

class AdsUserRecommendation(models.Model):
    user_id = models.CharField(primary_key=True, max_length=50, verbose_name="用户ID")
    recommend_sights_json = models.JSONField(blank=True, null=True, verbose_name="推荐景点")
    recommend_foods_json = models.JSONField(blank=True, null=True, verbose_name="推荐美食")

    class Meta:
        managed = False
        db_table = 'ads_user_recommendation'
        verbose_name = "ALS 推荐结果"
        verbose_name_plural = verbose_name


class AdsItemReviewStats(models.Model):
    item_id = models.CharField(primary_key=True, max_length=50, verbose_name="物品ID")
    item_type = models.CharField(max_length=20, verbose_name="类型")
    review_count = models.IntegerField(blank=True, null=True, verbose_name="评论数")
    avg_rating = models.FloatField(blank=True, null=True, verbose_name="平均评分")
    latest_review_time = models.DateTimeField(blank=True, null=True, verbose_name="最新评论时间")
    image_review_count = models.IntegerField(blank=True, null=True, verbose_name="带图评论数")
    high_rating_ratio = models.FloatField(blank=True, null=True, verbose_name="高分评论占比")
    mid_rating_ratio = models.FloatField(blank=True, null=True, verbose_name="中分评论占比")
    low_rating_ratio = models.FloatField(blank=True, null=True, verbose_name="低分评论占比")
    keyword_json = models.TextField(blank=True, null=True, verbose_name="关键词JSON")
    city_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="城市")

    class Meta:
        managed = False
        db_table = 'ads_item_review_stats'
        unique_together = (('item_id', 'item_type'),)
        verbose_name = "评论摘要"
        verbose_name_plural = verbose_name


class AdsItemReviewHighlights(models.Model):
    item_id = models.CharField(primary_key=True, max_length=50, verbose_name="物品ID")
    item_type = models.CharField(max_length=20, verbose_name="类型")
    bubble_comments_json = models.TextField(blank=True, null=True, verbose_name="冒泡评论JSON")
    hot_keywords_json = models.TextField(blank=True, null=True, verbose_name="热门关键词JSON")
    update_time = models.DateTimeField(blank=True, null=True, verbose_name="更新时间")

    class Meta:
        managed = False
        db_table = 'ads_item_review_highlights'
        unique_together = (('item_id', 'item_type'),)
        verbose_name = "评论高亮"
        verbose_name_plural = verbose_name


class AdsItemReviewDetail(models.Model):
    id = models.BigIntegerField(primary_key=True, verbose_name="ID")
    source = models.CharField(max_length=20, blank=True, null=True, verbose_name="来源")
    user_id = models.CharField(max_length=50, blank=True, null=True, verbose_name="用户ID")
    user_nick = models.CharField(max_length=255, blank=True, null=True, verbose_name="用户昵称")
    user_image = models.TextField(blank=True, null=True, verbose_name="用户头像")
    item_id = models.CharField(max_length=50, blank=True, null=True, verbose_name="物品ID")
    item_type = models.CharField(max_length=20, blank=True, null=True, verbose_name="类型")
    rating = models.FloatField(blank=True, null=True, verbose_name="评分")
    content = models.TextField(blank=True, null=True, verbose_name="评论内容")
    image_urls = models.TextField(blank=True, null=True, verbose_name="评论图片")
    publish_time = models.DateTimeField(blank=True, null=True, verbose_name="发布时间")

    class Meta:
        managed = False
        db_table = 'ads_item_review_detail'
        verbose_name = "评论明细"
        verbose_name_plural = verbose_name
