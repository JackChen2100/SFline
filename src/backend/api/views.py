import json

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import DatabaseError
from django.db.models import Avg, Count, Max, Sum
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, serializers, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (
    AdsItemInfo,
    AdsItemReviewDetail,
    AdsItemReviewHighlights,
    AdsItemReviewStats,
    AdsPopularFoods,
    AdsPopularSights,
    AdsSightFoodMapping,
    AdsUserRecommendation,
    Favorite,
    Review,
)
from .serializers import (
    AdsItemInfoSerializer,
    AdsPopularFoodsSerializer,
    AdsPopularSightsSerializer,
    AdsSightFoodMappingSerializer,
    AdsUserRecommendationSerializer,
    FavoriteSerializer,
    ReviewSerializer,
)


def parse_json_value(value, default):
    if value in (None, ""):
        return default
    if isinstance(value, (list, dict)):
        return value
    try:
        return json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return default


def split_images(image_urls):
    if not image_urls:
        return []
    if isinstance(image_urls, list):
        return image_urls
    return [img.strip() for img in str(image_urls).split(",") if img.strip()]


def serialize_review_payload(payload, source):
    publish_time = payload.get("publish_time")
    return {
        "id": payload.get("id"),
        "source": source,
        "user_id": payload.get("user_id"),
        "user_nick": payload.get("user_nick") or payload.get("user_id") or "匿名用户",
        "user_image": payload.get("user_image"),
        "rating": payload.get("rating"),
        "content": payload.get("content"),
        "image_urls": split_images(payload.get("image_urls")),
        "publish_time": publish_time.isoformat() if publish_time else None,
    }


def load_review_stats(item):
    if not item:
        return None
    try:
        stats = AdsItemReviewStats.objects.filter(
            item_id=item.item_id,
            item_type=item.item_type,
        ).first()
    except DatabaseError:
        stats = None

    if stats:
        return {
            "item_id": item.item_id,
            "item_type": item.item_type,
            "review_count": stats.review_count or item.comment_count or 0,
            "avg_rating": stats.avg_rating or item.score or 0,
            "latest_review_time": (
                stats.latest_review_time.isoformat() if stats.latest_review_time else None
            ),
            "image_review_count": stats.image_review_count or 0,
            "high_rating_ratio": stats.high_rating_ratio or 0,
            "mid_rating_ratio": stats.mid_rating_ratio or 0,
            "low_rating_ratio": stats.low_rating_ratio or 0,
            "keyword_json": parse_json_value(stats.keyword_json, []),
            "city_name": stats.city_name or item.city_name,
            "crawler_ready": True,
        }

    user_summary = Review.objects.filter(
        item_id=item.item_id,
        item_type=item.item_type,
    ).aggregate(
        user_review_count=Count("id"),
        latest_review_time=Max("create_time"),
    )

    return {
        "item_id": item.item_id,
        "item_type": item.item_type,
        "review_count": item.comment_count or user_summary["user_review_count"] or 0,
        "avg_rating": item.score or 0,
        "latest_review_time": (
            user_summary["latest_review_time"].isoformat()
            if user_summary["latest_review_time"]
            else None
        ),
        "image_review_count": 0,
        "high_rating_ratio": 0,
        "mid_rating_ratio": 0,
        "low_rating_ratio": 0,
        "keyword_json": [],
        "city_name": item.city_name,
        "crawler_ready": False,
    }


class ItemViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AdsItemInfo.objects.all()
    serializer_class = AdsItemInfoSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["item_type", "city_name"]
    search_fields = ["item_id", "name", "tags", "intro", "signature_dishes"]
    ordering_fields = ["score", "comment_count", "price"]

    def retrieve(self, request, *args, **kwargs):
        item_id = kwargs.get("pk")
        item = AdsItemInfo.objects.filter(item_id=item_id).first()
        if not item:
            return Response(
                {"detail": f"Item {item_id} not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = self.get_serializer(item)
        return Response(serializer.data)


class PopularSightsView(generics.ListAPIView):
    queryset = AdsPopularSights.objects.all().order_by("-score", "-comment_count")
    serializer_class = AdsPopularSightsSerializer


class PopularFoodsView(generics.ListAPIView):
    queryset = AdsPopularFoods.objects.all().order_by("-score", "-comment_count")
    serializer_class = AdsPopularFoodsSerializer


class RecommendationView(APIView):
    def get(self, request, user_id):
        recommendation = AdsUserRecommendation.objects.filter(user_id=user_id).first()
        if recommendation:
            return Response(AdsUserRecommendationSerializer(recommendation).data)

        return Response(
            {
                "user_id": user_id,
                "recommend_sights_json": [],
                "recommend_foods_json": [],
            }
        )


class SightFoodMappingView(generics.RetrieveAPIView):
    queryset = AdsSightFoodMapping.objects.all()
    serializer_class = AdsSightFoodMappingSerializer
    lookup_field = "sight_id"


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response(
                {"error": "用户名和密码不能为空"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {"error": "该用户名已被注册"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user = User.objects.create_user(username=username, password=password)
            return Response({"message": "注册成功", "username": user.username})
        except Exception as exc:  # pragma: no cover - defensive path
            return Response(
                {"error": str(exc)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class LoginView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username:
            return Response(
                {"error": "请输入账号"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = authenticate(username=username, password=password)
        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response(
                {
                    "message": "登录成功",
                    "user_id": user.username,
                    "role": "admin" if user.is_superuser else "user",
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                }
            )

        exists = AdsUserRecommendation.objects.filter(user_id=username).exists()
        if exists:
            return Response(
                {
                    "message": "登录成功 (测试账号)",
                    "user_id": username,
                    "role": "user",
                    "access": None,
                }
            )

        return Response(
            {"error": "账号或密码错误"},
            status=status.HTTP_401_UNAUTHORIZED,
        )


class AnalysisView(APIView):
    def get(self, request):
        mode = request.query_params.get("mode")
        items = AdsItemInfo.objects.all()

        tag_counter = {}
        tag_rows = items.values("tags")[:3000]
        for row in tag_rows:
            tags = row["tags"]
            if not tags:
                continue
            for tag in str(tags).replace("，", ",").split(","):
                clean_tag = tag.strip()
                if clean_tag and clean_tag not in ["普通景区", "其他"]:
                    tag_counter[clean_tag] = tag_counter.get(clean_tag, 0) + 1

        tag_cloud = [
            {"name": key, "value": value}
            for key, value in sorted(
                tag_counter.items(),
                key=lambda item: item[1],
                reverse=True,
            )[:100]
        ]

        if mode != "dashboard":
            return Response(tag_cloud)

        sight_qs = items.filter(item_type="sight")
        food_qs = items.filter(item_type="food")
        city_hotspots = list(
            items.exclude(city_name__isnull=True)
            .exclude(city_name="")
            .values("city_name")
            .annotate(
                item_count=Count("item_id"),
                total_comments=Sum("comment_count"),
                avg_score=Avg("score"),
            )
            .order_by("-total_comments", "-item_count")[:8]
        )

        food_prices = food_qs.exclude(price__isnull=True).values_list("price", flat=True)
        price_distribution = {
            "0-50元": 0,
            "50-100元": 0,
            "100-200元": 0,
            "200-500元": 0,
            "500元+": 0,
        }
        for price in food_prices:
            if price < 50:
                price_distribution["0-50元"] += 1
            elif price < 100:
                price_distribution["50-100元"] += 1
            elif price < 200:
                price_distribution["100-200元"] += 1
            elif price < 500:
                price_distribution["200-500元"] += 1
            else:
                price_distribution["500元+"] += 1

        top_comment_items = list(
            items.exclude(comment_count__isnull=True)
            .order_by("-comment_count", "-score")
            .values(
                "item_id",
                "item_type",
                "name",
                "city_name",
                "score",
                "comment_count",
            )[:6]
        )

        try:
            review_rollup = AdsItemReviewStats.objects.aggregate(
                review_total=Sum("review_count"),
                image_review_total=Sum("image_review_count"),
            )
        except DatabaseError:
            review_rollup = {"review_total": Review.objects.count(), "image_review_total": 0}

        summary = {
            "total_items": items.count(),
            "sight_count": sight_qs.count(),
            "food_count": food_qs.count(),
            "city_count": items.exclude(city_name__isnull=True)
            .exclude(city_name="")
            .values("city_name")
            .distinct()
            .count(),
            "review_total": review_rollup["review_total"] or 0,
            "image_review_total": review_rollup["image_review_total"] or 0,
        }

        return Response(
            {
                "tag_cloud": tag_cloud,
                "city_hotspots": city_hotspots,
                "price_distribution": [
                    {"name": key, "value": value}
                    for key, value in price_distribution.items()
                ],
                "top_comment_items": top_comment_items,
                "summary": summary,
            }
        )


class MapDataView(APIView):
    def get(self, request):
        city_name = request.query_params.get("city")
        item_type = request.query_params.get("type", "all")
        limit = min(int(request.query_params.get("limit", 300)), 500)

        base_qs = AdsItemInfo.objects.exclude(lat__isnull=True).exclude(lon__isnull=True)
        if city_name:
            base_qs = base_qs.filter(city_name=city_name)

        base_values = (
            "item_id",
            "item_type",
            "name",
            "city_name",
            "lat",
            "lon",
            "score",
            "comment_count",
            "main_image",
            "price",
            "tags",
        )

        sights = []
        foods = []
        if item_type in ("all", "sight"):
            sights = list(
                base_qs.filter(item_type="sight")
                .order_by("-comment_count", "-score")
                .values(*base_values)[:limit]
            )
        if item_type in ("all", "food"):
            foods = list(
                base_qs.filter(item_type="food")
                .order_by("-comment_count", "-score")
                .values(*base_values)[:limit]
            )

        cities = list(
            AdsItemInfo.objects.exclude(city_name__isnull=True)
            .exclude(city_name="")
            .values_list("city_name", flat=True)
            .distinct()
            .order_by("city_name")[:100]
        )
        return Response({"sights": sights, "foods": foods, "cities": cities})


class ItemMapView(APIView):
    def get(self, request, item_type, item_id):
        item = get_object_or_404(AdsItemInfo, item_id=item_id)
        payload = {
            "item": AdsItemInfoSerializer(item).data,
            "markers": [],
        }

        if item_type == "sight":
            mapping = AdsSightFoodMapping.objects.filter(sight_id=item_id).first()
            nearby_foods = parse_json_value(
                getattr(mapping, "nearby_food_json", None),
                [],
            )
            food_ids = [food.get("shop_id") for food in nearby_foods if food.get("shop_id")]
            food_lookup = {
                str(food.item_id): food
                for food in AdsItemInfo.objects.filter(item_id__in=food_ids)
            }

            payload["markers"].append(
                {
                    "id": item.item_id,
                    "item_type": "sight",
                    "name": item.name,
                    "lat": item.lat,
                    "lon": item.lon,
                    "score": item.score,
                    "address": item.address,
                    "main_image": item.main_image,
                }
            )

            for food in nearby_foods:
                detail = food_lookup.get(str(food.get("shop_id")))
                payload["markers"].append(
                    {
                        "id": food.get("shop_id"),
                        "item_type": "food",
                        "name": food.get("shop_name"),
                        "lat": getattr(detail, "lat", None),
                        "lon": getattr(detail, "lon", None),
                        "score": food.get("food_score"),
                        "price": food.get("avg_price"),
                        "distance_km": food.get("dist_km"),
                        "food_type": food.get("food_type"),
                        "main_image": getattr(detail, "main_image", None),
                    }
                )
            payload["mapping_update_time"] = (
                mapping.update_time.isoformat()
                if mapping and getattr(mapping, "update_time", None)
                else None
            )
            return Response(payload)

        payload["markers"].append(
            {
                "id": item.item_id,
                "item_type": item.item_type,
                "name": item.name,
                "lat": item.lat,
                "lon": item.lon,
                "score": item.score,
                "address": item.address,
                "main_image": item.main_image,
            }
        )
        return Response(payload)


class FavoriteView(APIView):
    def get(self, request):
        user_id = request.query_params.get("user_id")
        if not user_id:
            return Response([])
        favorites = Favorite.objects.filter(user_id=user_id).order_by("-create_time")
        result = []
        for favorite in favorites:
            item = AdsItemInfo.objects.filter(item_id=favorite.item_id).first()
            if not item:
                continue
            result.append(
                {
                    "item_id": item.item_id,
                    "item_type": item.item_type,
                    "name": item.name,
                    "city_name": item.city_name,
                    "main_image": item.main_image,
                    "score": item.score,
                    "price": item.price,
                    "create_time": favorite.create_time,
                }
            )
        return Response(result)

    def post(self, request):
        serializer = FavoriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        Favorite.objects.get_or_create(**serializer.validated_data)
        return Response({"message": "Favorited"})

    def delete(self, request):
        user_id = request.query_params.get("user_id")
        item_id = request.query_params.get("item_id")
        if user_id and item_id:
            Favorite.objects.filter(user_id=user_id, item_id=item_id).delete()
        return Response({"message": "Unfavorited"})


class ReviewSummaryView(APIView):
    def get(self, request, item_type, item_id):
        item = AdsItemInfo.objects.filter(item_id=item_id, item_type=item_type).first()
        if not item:
            item = AdsItemInfo.objects.filter(item_id=item_id).first()
        if not item:
            return Response(
                {"detail": "Item not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(load_review_stats(item))


class ReviewHighlightsView(APIView):
    def get(self, request, item_type, item_id):
        try:
            highlights = AdsItemReviewHighlights.objects.filter(
                item_id=item_id,
                item_type=item_type,
            ).first()
        except DatabaseError:
            highlights = None

        bubble_comments = []
        hot_keywords = []
        if highlights:
            bubble_comments = parse_json_value(highlights.bubble_comments_json, [])
            hot_keywords = parse_json_value(highlights.hot_keywords_json, [])

        if not bubble_comments:
            fallback_reviews = Review.objects.filter(
                item_id=item_id,
                item_type=item_type,
            ).order_by("-create_time")[:10]
            bubble_comments = [
                {
                    "id": review.id,
                    "user_id": review.user_id,
                    "user_nick": review.user_id,
                    "rating": review.rating,
                    "content": review.content[:60],
                    "publish_time": review.create_time.isoformat(),
                }
                for review in fallback_reviews
            ]

        return Response(
            {
                "item_id": item_id,
                "item_type": item_type,
                "bubble_comments": bubble_comments,
                "hot_keywords": hot_keywords,
            }
        )


class ReviewListView(APIView):
    def get(self, request, item_type, item_id):
        page = max(int(request.query_params.get("page", 1)), 1)
        page_size = min(int(request.query_params.get("page_size", 10)), 30)
        source = request.query_params.get("source", "all")
        sort = request.query_params.get("sort", "latest")

        merged_reviews = []
        if source in ("all", "crawler"):
            try:
                crawler_rows = AdsItemReviewDetail.objects.filter(
                    item_id=item_id,
                    item_type=item_type,
                ).order_by("-publish_time")[:200]
                for row in crawler_rows:
                    merged_reviews.append(
                        serialize_review_payload(
                            {
                                "id": row.id,
                                "user_id": row.user_id,
                                "user_nick": row.user_nick,
                                "user_image": row.user_image,
                                "rating": row.rating,
                                "content": row.content,
                                "image_urls": row.image_urls,
                                "publish_time": row.publish_time,
                            },
                            row.source or "crawler",
                        )
                    )
            except DatabaseError:
                pass

        if source in ("all", "user"):
            user_rows = Review.objects.filter(item_id=item_id, item_type=item_type).order_by(
                "-create_time"
            )[:200]
            for row in user_rows:
                merged_reviews.append(
                    serialize_review_payload(
                        {
                            "id": row.id,
                            "user_id": row.user_id,
                            "user_nick": row.user_id,
                            "user_image": None,
                            "rating": row.rating,
                            "content": row.content,
                            "image_urls": None,
                            "publish_time": row.create_time,
                        },
                        "user",
                    )
                )

        if sort == "rating":
            merged_reviews.sort(
                key=lambda review: review.get("rating") or 0,
                reverse=True,
            )
        else:
            merged_reviews.sort(
                key=lambda review: review.get("publish_time") or "",
                reverse=True,
            )

        total = len(merged_reviews)
        start = (page - 1) * page_size
        end = start + page_size
        return Response(
            {
                "count": total,
                "page": page,
                "page_size": page_size,
                "results": merged_reviews[start:end],
            }
        )


class ReviewManageView(APIView):
    def post(self, request):
        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save()
        return Response(ReviewSerializer(review).data, status=status.HTTP_201_CREATED)

    def delete(self, request, review_id):
        user_id = request.query_params.get("user_id")
        review = get_object_or_404(Review, id=review_id)
        if user_id and review.user_id != user_id:
            return Response(
                {"error": "只能删除自己的评论"},
                status=status.HTTP_403_FORBIDDEN,
            )
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
