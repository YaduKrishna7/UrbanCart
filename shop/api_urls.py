from rest_framework.routers import DefaultRouter
from .api_views import ProductViewSet, OrderViewSet

router = DefaultRouter()
router.register('products',ProductViewSet,basename='api-products')
router.register('orders',OrderViewSet,basename='api-orders')

urlpatterns = router.urls