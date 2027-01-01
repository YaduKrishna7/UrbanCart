from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from django.db import transaction, IntegrityError
from .models import Customer, Product
from .forms import RegisterForm, LoginForm, CustomerProfileForm
from .models import Order, OrderItem


# Homepage
def home(request):
    products = Product.objects.filter(is_active=True).order_by('-id')
    return render(request, 'shop/home.html', {'products': products})

# Customer registration
@never_cache
def register_view(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    user = form.save()
                    Customer.objects.create(
                        user=user,
                        name=user.get_full_name(),
                        email=form.cleaned_data['email'],
                        phone_number=form.cleaned_data['phone_number'],
                        address=form.cleaned_data['address']
                    )

            except IntegrityError:
                form.add_error(None,'Unable to create account. The account details may already exist.')

            else:
                messages.success(request,'Registration successful. Please log in.')
                return redirect('login')

    else:
        form = RegisterForm()

    return render(request,'shop/register.html',{'form': form})

# Customer login
@never_cache
def login_view(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = LoginForm(request=request,data=request.POST)

        if form.is_valid():
            user = form.get_user()
            if not Customer.objects.filter(user=user).exists():
                form.add_error(None,'No customer profile is linked to this account.')
            else:
                login(request, user)
                messages.success(request,f'Welcome back, {user.first_name or user.username}!')
                return redirect('home')

    else:
        form = LoginForm(request=request)

    return render(request,'shop/login.html',{'form': form})

# Customer logout
@login_required(login_url='login')
@require_POST
@never_cache
def logout_view(request):
    logout(request)
    messages.success(request,'You have been logged out successfully.')
    return redirect('login')

# View customer profile
@login_required(login_url='login')
@never_cache
def profile_view(request):
    customer = get_object_or_404(Customer,user=request.user)
    return render(request,'shop/profile.html',{'customer': customer})

# Update customer profile
@login_required(login_url='login')
@never_cache
def profile_edit(request):
    customer = get_object_or_404(Customer,user=request.user)

    if request.method == 'POST':
        form = CustomerProfileForm(request.POST,instance=customer)

        if form.is_valid():
            try:
                with transaction.atomic():
                    customer = form.save()
                    user = request.user
                    user.email = customer.email
                    user.save(update_fields=['email'])

            except IntegrityError:
                form.add_error(None,'Unable to update profile. Please try again.')

            else:
                messages.success(request,'Profile updated successfully.')
                return redirect('profile')

    else:
        form = CustomerProfileForm(instance=customer)

    return render(request,'shop/profile_edit.html',{'form': form})

# Delete customer account and profile
@login_required(login_url='login')
@require_POST
@never_cache
def profile_delete(request):

    with transaction.atomic():
        customer = get_object_or_404(Customer.objects.select_for_update(),user=request.user)

        # Preserve existing order history
        if customer.orders.exists():
            messages.error(request,'Your account cannot be deleted because it contains order history.')
            return redirect('profile')

        user = request.user
        user.delete()

    logout(request)
    messages.success(request,'Your account has been deleted successfully.')
    return redirect('home')

# Individual product details and recently viewed products
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    recent = request.session.get('recently_viewed', [])

    if product.id in recent:
        recent.remove(product.id)

    recent.insert(0, product.id)
    request.session['recently_viewed'] = recent[:5]
    return render(request, 'shop/product_detail.html', {'product': product})

# Recently viewed products
def recently_viewed(request):
    ids = request.session.get('recently_viewed', [])
    products = Product.objects.filter(id__in=ids, is_active=True)
    product_map = {p.id: p for p in products}
    return render(request, 'shop/recently_viewed.html', {'products': [product_map[i] for i in ids if i in product_map]})

# Add product to session cart
@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)

    cart = request.session.get('cart', {})
    key = str(product.id)
    quantity = cart.get(key, 0) + 1

    if quantity > product.stock:
        messages.error(request, 'Insufficient stock.')
    else:
        cart[key] = quantity
        request.session['cart'] = cart
        messages.success(request, 'Product added to cart.')

    return redirect('home')

# Display shopping cart
def cart_view(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0
    products = Product.objects.filter(id__in=cart.keys())

    for product in products:
        quantity = cart[str(product.id)]
        subtotal = product.price * quantity
        total += subtotal

        items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })
    return render(request, 'shop/cart.html', {'items': items,'total': total})

# Update product quantity
@require_POST
def update_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart = request.session.get('cart', {})

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        messages.error(request, 'Invalid quantity.')
        return redirect('cart')

    if quantity < 1 or quantity > product.stock:
        messages.error(request, 'Invalid quantity or insufficient stock.')
    elif str(product_id) in cart:
        cart[str(product_id)] = quantity
        request.session['cart'] = cart
        messages.success(request, 'Cart updated.')

    return redirect('cart')

# Remove product from cart
@require_POST
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    cart.pop(str(product_id), None)
    request.session['cart'] = cart

    messages.success(request, 'Product removed.')
    return redirect('cart')

# Checkout and order creation
@login_required(login_url='login')
@require_POST
def checkout(request):
    customer = get_object_or_404(Customer, user=request.user)
    cart = request.session.get('cart', {})
    if not cart:
        messages.error(request, 'Your cart is empty.')
        return redirect('cart')
    with transaction.atomic():
        products = Product.objects.select_for_update().filter(id__in=cart.keys(),is_active=True)
        product_map = {str(p.id): p for p in products}

        # Validate all products before creating the order
        for product_id, quantity in cart.items():
            product = product_map.get(product_id)

            if not product or quantity < 1 or product.stock < quantity:
                messages.error(request,'A product is unavailable or has insufficient stock.')
                return redirect('cart')

        order = Order.objects.create(customer=customer,status='Pending')
        for product_id, quantity in cart.items():
            product = product_map[product_id]

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price)
            product.stock -= quantity
            product.save(update_fields=['stock'])

    request.session['cart'] = {}
    messages.success(request, 'Order placed successfully.')
    return redirect('order_detail', order_id=order.id)

# Customer order history
@login_required(login_url='login')
@never_cache
def my_orders(request):
    orders = Order.objects.filter(customer__user=request.user).order_by('-order_date')
    return render(request, 'shop/orders.html', {'orders': orders})

# Individual order details
@login_required(login_url='login')
@never_cache
def order_detail(request, order_id):
    order = get_object_or_404(Order,id=order_id,customer__user=request.user)
    items = order.items.select_related('product')
    total = sum(item.price * item.quantity for item in items)
    return render(request, 'shop/order_detail.html', {'order': order,'items': items,'total': total})

# Cancel pending order and restore stock
@login_required(login_url='login')
@require_POST
def cancel_order(request, order_id):

    with transaction.atomic():
        order = get_object_or_404(Order.objects.select_for_update(),id=order_id,customer__user=request.user)

        if order.status != 'Pending':
            messages.error(request,'Only pending orders can be cancelled.')
            return redirect('order_detail', order_id=order.id)

        for item in order.items.all():
            product = Product.objects.select_for_update().get(id=item.product_id)
            product.stock += item.quantity
            product.save(update_fields=['stock'])

        order.status = 'Cancelled'
        order.save(update_fields=['status'])

    messages.success(request, 'Order cancelled successfully.')
    return redirect('my_orders')