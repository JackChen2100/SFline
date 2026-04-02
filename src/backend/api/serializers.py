from rest_framework import serializers
from .models import (
    AdsItemInfo,
    AdsPopularSights,
    AdsPopularFoods,
    AdsSightFoodMapping,
    AdsUserRecommendation,
    AdsItemReviewStats,
    AdsItemReviewHighlights,
    AdsItemReviewDetail,
    Review,
    Favorite,
)

class AdsItemInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdsItemInfo
        fields = '__all__'

class AdsPopularSightsSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdsPopularSights
        fields = '__all__'

class AdsPopularFoodsSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdsPopularFoods
        fields = '__all__'

class AdsSightFoodMappingSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdsSightFoodMapping
        fields = '__all__'

class AdsUserRecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdsUserRecommendation
        fields = '__all__'


class AdsItemReviewStatsSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdsItemReviewStats
        fields = '__all__'


class AdsItemReviewHighlightsSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdsItemReviewHighlights
        fields = '__all__'


class AdsItemReviewDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdsItemReviewDetail
        fields = '__all__'


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = '__all__'
        read_only_fields = ('id', 'create_time')


class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = '__all__'
