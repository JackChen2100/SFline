"""
URL configuration for backend project.
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from api.views import (
    ItemViewSet, 
    PopularSightsView, 
    PopularFoodsView, 
    RecommendationView, 
    SightFoodMappingView,
    LoginView,
    RegisterView, # 确保引入了 RegisterView
    AnalysisView,
    MapDataView,
    FavoriteView,
    ItemMapView,
    ReviewSummaryView,
    ReviewHighlightsView,
    ReviewListView,
    ReviewManageView,
)

router = DefaultRouter()
router.register(r'items', ItemViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    
    path('api/popular/sights/', PopularSightsView.as_view(), name='popular-sights'),
    path('api/popular/foods/', PopularFoodsView.as_view(), name='popular-foods'),
    path('api/recommend/<str:user_id>/', RecommendationView.as_view(), name='user-recommend'),
    path('api/mapping/<str:sight_id>/', SightFoodMappingView.as_view(), name='sight-food-mapping'),
    
    # 认证接口
    path('api/login/', LoginView.as_view(), name='login'),
    path('api/register/', RegisterView.as_view(), name='register'), # 关键：注册接口
    
    # 功能接口
    path('api/analysis/', AnalysisView.as_view(), name='analysis'),
    path('api/map/data/', MapDataView.as_view(), name='map-data'),
    path('api/map/item/<str:item_type>/<str:item_id>/', ItemMapView.as_view(), name='item-map'),
    path('api/favorites/', FavoriteView.as_view(), name='favorites'),
    path('api/reviews/<str:item_type>/<str:item_id>/summary/', ReviewSummaryView.as_view(), name='review-summary'),
    path('api/reviews/<str:item_type>/<str:item_id>/highlights/', ReviewHighlightsView.as_view(), name='review-highlights'),
    path('api/reviews/<str:item_type>/<str:item_id>/', ReviewListView.as_view(), name='review-list'),
    path('api/reviews/', ReviewManageView.as_view(), name='review-create'),
    path('api/reviews/<int:review_id>/', ReviewManageView.as_view(), name='review-delete'),
]
