from django.contrib import admin
from .models import (
    AdsItemInfo, AdsPopularSights, AdsPopularFoods, 
    AdsSightFoodMapping, AdsUserRecommendation,
    Review, Favorite
)

# ==========================================
# 1. 业务数据管理 (可读写)
# ==========================================

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'item_id', 'item_type', 'rating', 'create_time')
    list_filter = ('item_type', 'rating')
    search_fields = ('user_id', 'content')
    date_hierarchy = 'create_time'

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'item_id', 'item_type', 'create_time')
    list_filter = ('item_type',)
    search_fields = ('user_id', 'item_id')

# ==========================================
# 2. 大数据 ADS 管理 (只读)
# ==========================================

class ReadOnlyAdmin(admin.ModelAdmin):
    """只读 Admin 基类"""
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False
    def has_change_permission(self, request, obj=None):
        return False

@admin.register(AdsItemInfo)
class AdsItemInfoAdmin(ReadOnlyAdmin):
    list_display = ('item_id', 'name', 'item_type', 'city_name', 'score', 'price')
    list_filter = ('item_type', 'city_name')
    search_fields = ('name', 'tags')
    list_per_page = 20

@admin.register(AdsPopularSights)
class AdsPopularSightsAdmin(ReadOnlyAdmin):
    list_display = ('sight_name', 'score', 'comment_count')
    ordering = ('-score', '-comment_count')

@admin.register(AdsPopularFoods)
class AdsPopularFoodsAdmin(ReadOnlyAdmin):
    list_display = ('shop_name', 'avg_price', 'score', 'food_type')
    list_filter = ('food_type',)

@admin.register(AdsUserRecommendation)
class AdsUserRecommendationAdmin(ReadOnlyAdmin):
    list_display = ('user_id',)
    search_fields = ('user_id',)

@admin.register(AdsSightFoodMapping)
class AdsSightFoodMappingAdmin(ReadOnlyAdmin):
    list_display = ('sight_name', 'sight_id')
    search_fields = ('sight_name',)
