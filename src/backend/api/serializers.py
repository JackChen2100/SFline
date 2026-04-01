from rest_framework import serializers
from .models import AdsItemInfo, AdsPopularSights, AdsPopularFoods, AdsSightFoodMapping, AdsUserRecommendation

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
