from django.db import models
from django.conf import settings
from decimal import Decimal
from django.core.validators import MinValueValidator

# Customer profile model
class Customer(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='customer_profile',
        null=True,
        blank=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15,blank=True)
    address = models.TextField(blank=True)
    def __str__(self):
        return f"{self.name} ({self.email})"

# Product model
class Product(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10,decimal_places=2,validators=[MinValueValidator(Decimal('0.01'))])
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to='products/',blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(price__gt=0),name='product_positive_price'),
            models.CheckConstraint(condition=models.Q(stock__gte=0),name='product_non_negative_stock'),
            ]
    def __str__(self):
        return self.name

# Order model
class Order(models.Model):
    customer = models.ForeignKey(Customer,on_delete=models.CASCADE,related_name='orders')
    order_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20,default='Pending')
    def __str__(self):
        return (f"Order #{self.id} by "f"{self.customer.name} - {self.status}")

# Order item model
class OrderItem(models.Model):
    order = models.ForeignKey(Order,on_delete=models.CASCADE,related_name='items')
    product = models.ForeignKey(Product,on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10,decimal_places=2)
    def __str__(self):
        return (f"{self.quantity} x {self.product.name} "f"(Order #{self.order.id})")