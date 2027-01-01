from rest_framework import serializers
from .models import Product, Order, OrderItem

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'description',
            'price',
            'stock',
            'image',
            'is_active',
        ]

class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name',read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'product',
            'product_name',
            'quantity',
            'price',
            'subtotal',
        ]

    def get_subtotal(self, obj):
        return obj.price * obj.quantity

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True,read_only=True)
    customer_name = serializers.CharField(source='customer.name',read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Order

        fields = [
            'id',
            'customer',
            'customer_name',
            'order_date',
            'status',
            'items',
            'total',
        ]

        read_only_fields = fields

    def get_total(self, obj):
        return sum(item.price * item.quantity for item in obj.items.all())