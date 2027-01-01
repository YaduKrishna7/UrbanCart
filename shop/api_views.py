from django.db.models.deletion import ProtectedError
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import Product, Order
from .serializers import ProductSerializer, OrderSerializer

# Public read access, administrator write access
class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True

        return bool(request.user.is_authenticated and request.user.is_staff)

# Product CRUD API
class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        if self.request.user.is_staff:
            return Product.objects.all().order_by('-id')

        return Product.objects.filter(is_active=True).order_by('-id')

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)

        except ProtectedError:
            return Response({'error':'This product is associated with existing orders.'},status=status.HTTP_409_CONFLICT)

# Order listing and detail API
class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Order.objects.select_related('customer').prefetch_related('items__product').order_by('-order_date')

        if self.request.user.is_staff:
            return queryset

        return queryset.filter(customer__user=self.request.user)