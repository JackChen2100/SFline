from rest_framework import viewsets, generics, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from django.shortcuts import get_object_or_404
from django.db.models import Count
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken # 引入 JWT
from .models import AdsItemInfo, AdsPopularSights, AdsPopularFoods, AdsSightFoodMapping, AdsUserRecommendation, Favorite
from .serializers import (
    AdsItemInfoSerializer, 
    AdsPopularSightsSerializer, 
    AdsPopularFoodsSerializer,
    AdsSightFoodMappingSerializer,
    AdsUserRecommendationSerializer
)
from rest_framework.views import APIView
from rest_framework import serializers

# Favorite Serializer
class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = '__all__'

class ItemViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AdsItemInfo.objects.all()
    serializer_class = AdsItemInfoSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['item_type', 'city_name']
    search_fields = ['item_id', 'name', 'tags', 'intro', 'signature_dishes']
    ordering_fields = ['score', 'comment_count', 'price']
    
    def retrieve(self, request, *args, **kwargs):
        item_id = kwargs.get('pk')
        item = AdsItemInfo.objects.filter(item_id=item_id).first()
        if not item:
            return Response({'detail': f'Item {item_id} not found.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = self.get_serializer(item)
        return Response(serializer.data)

class PopularSightsView(generics.ListAPIView):
    queryset = AdsPopularSights.objects.all().order_by('-score', '-comment_count')
    serializer_class = AdsPopularSightsSerializer

class PopularFoodsView(generics.ListAPIView):
    queryset = AdsPopularFoods.objects.all().order_by('-score', '-comment_count')
    serializer_class = AdsPopularFoodsSerializer

class RecommendationView(generics.RetrieveAPIView):
    queryset = AdsUserRecommendation.objects.all()
    serializer_class = AdsUserRecommendationSerializer
    lookup_field = 'user_id'

class SightFoodMappingView(generics.RetrieveAPIView):
    queryset = AdsSightFoodMapping.objects.all()
    serializer_class = AdsSightFoodMappingSerializer
    lookup_field = 'sight_id'

class RegisterView(APIView):
    authentication_classes = [] # 注册不需要认证
    permission_classes = []

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response({'error': '用户名和密码不能为空'}, status=status.HTTP_400_BAD_REQUEST)
            
        if User.objects.filter(username=username).exists():
            return Response({'error': '该用户名已被注册'}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            user = User.objects.create_user(username=username, password=password)
            return Response({'message': '注册成功', 'username': user.username})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class LoginView(APIView):
    authentication_classes = [] # 登录不需要认证
    permission_classes = []

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username:
            return Response({'error': '请输入账号'}, status=status.HTTP_400_BAD_REQUEST)

        # 1. 尝试作为 Django 用户登录 (JWT)
        user = authenticate(username=username, password=password)
        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response({
                'message': '登录成功', 
                'user_id': user.username, 
                'role': 'admin' if user.is_superuser else 'user',
                'access': str(refresh.access_token), # 返回 Token
                'refresh': str(refresh),
            })
            
        # 2. 尝试作为大数据测试账号登录 (免密，无 Token)
        exists = AdsUserRecommendation.objects.filter(user_id=username).exists()
        if exists:
            return Response({
                'message': '登录成功 (测试账号)', 
                'user_id': username, 
                'role': 'user',
                'access': None # 测试账号没有 Token
            })
            
        return Response({'error': '账号或密码错误'}, status=status.HTTP_401_UNAUTHORIZED)

class AnalysisView(APIView):
    def get(self, request):
        items = AdsItemInfo.objects.all().values('tags')[:1000]
        tag_count = {}
        for item in items:
            tags = item['tags']
            if tags:
                tag_list = tags.replace('，', ',').split(',')
                for tag in tag_list:
                    tag = tag.strip()
                    if tag and tag not in ['普通景区', '其他']:
                        tag_count[tag] = tag_count.get(tag, 0) + 1
        result = [{'name': k, 'value': v} for k, v in tag_count.items()]
        result.sort(key=lambda x: x['value'], reverse=True)
        return Response(result[:100])

class MapDataView(APIView):
    def get(self, request):
        sights = AdsItemInfo.objects.filter(item_type='sight').values('item_id', 'name', 'lat', 'lon', 'score')[:500]
        foods = AdsItemInfo.objects.filter(item_type='food').values('item_id', 'name', 'lat', 'lon', 'score')[:500]
        return Response({'sights': list(sights), 'foods': list(foods)})

class FavoriteView(APIView):
    # 收藏接口需要认证 (如果有 Token)
    # 但为了兼容测试账号，我们暂时不强制 permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response([])
        favorites = Favorite.objects.filter(user_id=user_id).order_by('-create_time')
        result = []
        for fav in favorites:
            item = AdsItemInfo.objects.filter(item_id=fav.item_id).first()
            if item:
                result.append({
                    'item_id': item.item_id,
                    'item_type': item.item_type,
                    'name': item.name,
                    'main_image': item.main_image,
                    'score': item.score,
                    'create_time': fav.create_time
                })
        return Response(result)

    def post(self, request):
        user_id = request.data.get('user_id')
        item_id = request.data.get('item_id')
        item_type = request.data.get('item_type')
        if not all([user_id, item_id, item_type]):
            return Response({'error': 'Missing params'}, status=status.HTTP_400_BAD_REQUEST)
        Favorite.objects.get_or_create(user_id=user_id, item_id=item_id, item_type=item_type)
        return Response({'message': 'Favorited'})

    def delete(self, request):
        user_id = request.query_params.get('user_id')
        item_id = request.query_params.get('item_id')
        if user_id and item_id:
            Favorite.objects.filter(user_id=user_id, item_id=item_id).delete()
        return Response({'message': 'Unfavorited'})
