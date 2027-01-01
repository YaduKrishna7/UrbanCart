from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/delete/', views.profile_delete, name='profile_delete'),
    path('product/<int:product_id>/',views.product_detail, name='product_detail'),
    path('recently-viewed/',views.recently_viewed, name='recently_viewed'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/',views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:product_id>/',views.update_cart, name='update_cart'),
    path('cart/remove/<int:product_id>/',views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.my_orders, name='my_orders'),
    path('orders/<int:order_id>/',views.order_detail, name='order_detail'),
    path('orders/<int:order_id>/cancel/',views.cancel_order, name='cancel_order'),
]