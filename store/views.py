from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .models import Category, Product, Cart, CartItem, Order, OrderItem, Wishlist
import json
import urllib.request
import urllib.parse
import base64


def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        cart, _ = Cart.objects.get_or_create(session_key=session_key, user=None)
    return cart


def home(request):
    categories = Category.objects.all()
    featured = Product.objects.filter(is_featured=True, is_active=True)[:8]
    deals = Product.objects.filter(is_active=True, original_price__isnull=False).order_by('-id')[:8]
    new_arrivals = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    bestsellers = Product.objects.filter(is_active=True).order_by('-review_count')[:8]

    all_active = list(Product.objects.filter(is_active=True).order_by('-id'))

    def pick(n, pool):
        pool = list(pool) or all_active
        if not pool:
            return []
        return [pool[i % len(pool)] for i in range(n)]

    showcase = pick(5, featured)      # hero 3D card cluster
    spotlight = pick(5, bestsellers)  # the 5 framed hero photos
    quickpicks = pick(3, deals)       # the 3 aside quick-add cards

    total_products = Product.objects.filter(is_active=True).count()
    total_sellers = Product.objects.exclude(brand='').values('brand').distinct().count()

    return render(request, 'store/home.html', {
        'categories': categories,
        'featured': featured,
        'deals': deals,
        'new_arrivals': new_arrivals,
        'bestsellers': bestsellers,
        'showcase': showcase,
        'spotlight': spotlight,
        'quickpicks': quickpicks,
        'total_products': total_products,
        'total_sellers': total_sellers,
    })


def product_list(request):
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()
    category_slug = request.GET.get('category')
    query = request.GET.get('q', '')
    sort = request.GET.get('sort', 'default')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    selected_category = None

    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=selected_category)
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(brand__icontains=query))
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    sort_map = {
        'price_asc': 'price', 'price_desc': '-price',
        'rating': '-rating', 'newest': '-created_at', 'popular': '-review_count',
    }
    if sort in sort_map:
        products = products.order_by(sort_map[sort])

    return render(request, 'store/product_list.html', {
        'products': products,
        'categories': categories,
        'selected_category': selected_category,
        'query': query,
        'sort': sort,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related = Product.objects.filter(category=product.category, is_active=True).exclude(id=product.id)[:4]
    in_wishlist = False
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists()
    return render(request, 'store/product_detail.html', {
        'product': product,
        'related': related,
        'in_wishlist': in_wishlist,
    })


def cart_view(request):
    cart = get_or_create_cart(request)
    return render(request, 'store/cart.html', {'cart': cart})


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = get_or_create_cart(request)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += 1
        item.save()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'cart_count': cart.item_count, 'message': f'{product.name} added to cart!'})
    messages.success(request, f'{product.name} added to cart!')
    return redirect('cart')


def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    item.delete()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        cart = get_or_create_cart(request)
        return JsonResponse({'success': True, 'cart_count': cart.item_count, 'cart_total': str(cart.total)})
    return redirect('cart')


def update_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    qty = int(request.POST.get('quantity', 1))
    if qty > 0:
        item.quantity = qty
        item.save()
    else:
        item.delete()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        cart = get_or_create_cart(request)
        return JsonResponse({'success': True, 'subtotal': str(item.subtotal), 'cart_total': str(cart.total), 'cart_count': cart.item_count})
    return redirect('cart')


# ─────────────────────────────────────────────
#  PAYPAL SANDBOX  (pure stdlib, no extra deps)
# ─────────────────────────────────────────────

PAYPAL_BASE = {
    'sandbox': 'https://api-m.sandbox.paypal.com',
    'live':    'https://api-m.paypal.com',
}


def _paypal_base_url():
    return PAYPAL_BASE.get(getattr(settings, 'PAYPAL_MODE', 'sandbox'))


def _paypal_access_token():
    """Exchange client_id + secret for a short-lived Bearer token."""
    client_id     = getattr(settings, 'PAYPAL_CLIENT_ID', '')
    client_secret = getattr(settings, 'PAYPAL_CLIENT_SECRET', '')
    credentials   = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()

    url  = f"{_paypal_base_url()}/v1/oauth2/token"
    data = urllib.parse.urlencode({'grant_type': 'client_credentials'}).encode()
    req  = urllib.request.Request(url, data=data, headers={
        'Authorization': f'Basic {credentials}',
        'Content-Type':  'application/x-www-form-urlencoded',
    })
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())['access_token']


def _paypal_post(path, payload, token):
    url  = f"{_paypal_base_url()}{path}"
    data = json.dumps(payload).encode()
    req  = urllib.request.Request(url, data=data, headers={
        'Authorization': f'Bearer {token}',
        'Content-Type':  'application/json',
    })
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def _paypal_get(path, token):
    url = f"{_paypal_base_url()}{path}"
    req = urllib.request.Request(url, headers={
        'Authorization': f'Bearer {token}',
        'Content-Type':  'application/json',
    })
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


@login_required
def paypal_create_order(request):
    """
    Called by the PayPal JS SDK before the payment popup opens.
    Creates a PayPal order and returns the PayPal order ID to the frontend.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)

    cart = get_or_create_cart(request)
    if not cart.items.exists():
        return JsonResponse({'error': 'Cart is empty'}, status=400)

    try:
        token  = _paypal_access_token()
        amount = str(cart.total)

        # Build per-item breakdown so PayPal shows real product lines
        items = []
        for ci in cart.items.all():
            items.append({
                'name':       ci.product.name[:127],
                'unit_amount': {'currency_code': 'USD', 'value': str(ci.product.price)},
                'quantity':    str(ci.quantity),
            })

        payload = {
            'intent': 'CAPTURE',
            'purchase_units': [{
                'amount': {
                    'currency_code': 'USD',
                    'value': amount,
                    'breakdown': {
                        'item_total': {'currency_code': 'USD', 'value': amount},
                    },
                },
                'items': items,
            }],
        }
        result = _paypal_post('/v2/checkout/orders', payload, token)
        return JsonResponse({'id': result['id']})
    except Exception as exc:
        return JsonResponse({'error': str(exc)}, status=500)


@login_required
@csrf_exempt
def paypal_capture_order(request, paypal_order_id):
    """
    Called after the buyer approves the payment in the PayPal popup.
    Captures the funds and converts the cart into a confirmed order.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)

    try:
        body    = json.loads(request.body or '{}')
        address = body.get('address', '')
        phone   = body.get('phone', '')

        cart = get_or_create_cart(request)
        if not cart.items.exists():
            return JsonResponse({'error': 'Cart is empty'}, status=400)

        token  = _paypal_access_token()
        result = _paypal_post(
            f'/v2/checkout/orders/{paypal_order_id}/capture', {}, token
        )

        capture_status = result.get('status', '')
        if capture_status != 'COMPLETED':
            return JsonResponse(
                {'error': f'PayPal capture status: {capture_status}'},
                status=400,
            )

        # Create order in DB
        order = Order.objects.create(
            user=request.user,
            total_amount=cart.total,
            address=address,
            phone=phone,
            payment_method='PayPal',
            paypal_order_id=paypal_order_id,
            is_paid=True,
            status='confirmed',      # auto-confirm paid orders
        )
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
            )
        cart.items.all().delete()

        return JsonResponse({'order_id': order.id, 'redirect': f'/order/success/{order.id}/'})

    except Exception as exc:
        return JsonResponse({'error': str(exc)}, status=500)


@login_required
def checkout(request):
    cart = get_or_create_cart(request)
    if not cart.items.exists():
        return redirect('cart')
    if request.method == 'POST':
        address = request.POST.get('address')
        phone = request.POST.get('phone')
        payment = request.POST.get('payment_method', 'COD')
        order = Order.objects.create(
            user=request.user,
            total_amount=cart.total,
            address=address,
            phone=phone,
            payment_method=payment,
            is_paid=True
        )
        for item in cart.items.all():
            OrderItem.objects.create(order=order, product=item.product, quantity=item.quantity, price=item.product.price)
        cart.items.all().delete()
        messages.success(request, f'Order #{order.id} placed successfully!')
        return redirect('order_success', order_id=order.id)
    return render(request, 'store/checkout.html', {'cart': cart})


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'store/order_success.html', {'order': order})


@login_required
def orders(request):
    user_orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/orders.html', {'orders': user_orders})


@login_required
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    obj, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    if not created:
        obj.delete()
        in_wishlist = False
    else:
        in_wishlist = True
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'in_wishlist': in_wishlist})
    return redirect('product_detail', slug=product.slug)


@login_required
def wishlist(request):
    items = Wishlist.objects.filter(user=request.user).select_related('product')
    return render(request, 'store/wishlist.html', {'items': items})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect(request.GET.get('next', 'home'))
        messages.error(request, 'Invalid username or password.')
    return render(request, 'store/login.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        if password != password2:
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            messages.success(request, f'Welcome, {username}!')
            return redirect('home')
    return render(request, 'store/register.html')


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def profile(request):
    orders_count = Order.objects.filter(user=request.user).count()
    wishlist_count = Wishlist.objects.filter(user=request.user).count()
    return render(request, 'store/profile.html', {'orders_count': orders_count, 'wishlist_count': wishlist_count})


# ─────────────────────────────────────────────
#  ADMIN DASHBOARD VIEWS  (staff/superuser only)
# ─────────────────────────────────────────────
from functools import wraps
from django.db.models import Sum, Count, Avg
from django.db.models.functions import TruncDay, TruncMonth
from django.utils import timezone
import datetime

def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('/login/?next=' + request.path)
        if not (request.user.is_staff or request.user.is_superuser):
            messages.error(request, '🚫 Access denied. Admin privileges required.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


@admin_required
def admin_dashboard(request):
    today = timezone.now().date()
    month_start = today.replace(day=1)

    total_revenue = Order.objects.aggregate(r=Sum('total_amount'))['r'] or 0
    month_revenue = Order.objects.filter(created_at__date__gte=month_start).aggregate(r=Sum('total_amount'))['r'] or 0
    today_revenue = Order.objects.filter(created_at__date=today).aggregate(r=Sum('total_amount'))['r'] or 0

    total_orders   = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    today_orders   = Order.objects.filter(created_at__date=today).count()

    total_products  = Product.objects.count()
    active_products = Product.objects.filter(is_active=True).count()
    low_stock       = Product.objects.filter(stock__lt=10, is_active=True).count()

    total_customers = User.objects.filter(is_staff=False).count()
    new_customers   = User.objects.filter(date_joined__date__gte=month_start, is_staff=False).count()

    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:8]
    low_stock_products = Product.objects.filter(stock__lt=10).order_by('stock')[:6]

    # Revenue last 7 days for sparkline
    last7 = []
    for i in range(6, -1, -1):
        d = today - datetime.timedelta(days=i)
        rev = Order.objects.filter(created_at__date=d).aggregate(r=Sum('total_amount'))['r'] or 0
        last7.append({'day': d.strftime('%a'), 'revenue': float(rev)})

    top_products = (
        OrderItem.objects
        .values('product__name', 'product__id')
        .annotate(total_sold=Sum('quantity'), revenue=Sum('price'))
        .order_by('-total_sold')[:5]
    )

    order_status_counts = {
        s: Order.objects.filter(status=s).count()
        for s, _ in Order.STATUS_CHOICES
    }

    return render(request, 'store/admin/dashboard.html', {
        'total_revenue': total_revenue,
        'month_revenue': month_revenue,
        'today_revenue': today_revenue,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'today_orders': today_orders,
        'total_products': total_products,
        'active_products': active_products,
        'low_stock': low_stock,
        'total_customers': total_customers,
        'new_customers': new_customers,
        'recent_orders': recent_orders,
        'low_stock_products': low_stock_products,
        'last7': last7,
        'top_products': top_products,
        'order_status_counts': order_status_counts,
    })


@admin_required
def admin_orders(request):
    orders = Order.objects.select_related('user').order_by('-created_at')
    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(request, 'store/admin/orders.html', {
        'orders': orders,
        'status_filter': status_filter,
        'status_choices': Order.STATUS_CHOICES,
    })


@admin_required
def admin_order_update(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        order.status = request.POST.get('status', order.status)
        order.save()
        messages.success(request, f'Order #{order.id} updated to {order.get_status_display()}')
    return redirect('admin_orders')


@admin_required
def admin_products(request):
    products = Product.objects.select_related('category').order_by('-created_at')
    q = request.GET.get('q', '')
    if q:
        products = products.filter(Q(name__icontains=q) | Q(brand__icontains=q))
    all_products = Product.objects.all()
    return render(request, 'store/admin/products.html', {
        'products':        products,
        'q':               q,
        'total_count':     all_products.count(),
        'active_count':    all_products.filter(is_active=True).count(),
        'featured_count':  all_products.filter(is_featured=True).count(),
        'low_stock_count': all_products.filter(stock__lt=10).count(),
    })


@admin_required
def admin_product_toggle(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product.is_active = not product.is_active
    product.save()
    status = 'activated' if product.is_active else 'deactivated'
    messages.success(request, f'"{product.name}" {status}.')
    return redirect('admin_products')


@admin_required
def admin_product_featured(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product.is_featured = not product.is_featured
    product.save()
    return redirect('admin_products')


@admin_required
def admin_product_add(request):
    categories = Category.objects.all()
    if request.method == 'POST':
        try:
            Product.objects.create(
                name=request.POST['name'],
                category_id=request.POST['category'],
                price=request.POST['price'],
                original_price=request.POST.get('original_price') or None,
                stock=request.POST.get('stock', 100),
                brand=request.POST.get('brand', ''),
                description=request.POST.get('description', ''),
                image_url=request.POST.get('image_url', ''),
                delivery_time=request.POST.get('delivery_time', '2-3 days'),
                rating=request.POST.get('rating', 4.0),
                review_count=request.POST.get('review_count', 0),
                is_featured='is_featured' in request.POST,
                is_active=True,
            )
            messages.success(request, 'Product added successfully!')
            return redirect('admin_products')
        except Exception as e:
            messages.error(request, f'Error: {e}')
    return render(request, 'store/admin/product_form.html', {'categories': categories, 'product': None})


@admin_required
def admin_product_edit(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    categories = Category.objects.all()
    if request.method == 'POST':
        try:
            product.name = request.POST['name']
            product.category_id = request.POST['category']
            product.price = request.POST['price']
            product.original_price = request.POST.get('original_price') or None
            product.stock = request.POST.get('stock', product.stock)
            product.brand = request.POST.get('brand', '')
            product.description = request.POST.get('description', '')
            product.image_url = request.POST.get('image_url', '')
            product.delivery_time = request.POST.get('delivery_time', '2-3 days')
            product.rating = request.POST.get('rating', product.rating)
            product.review_count = request.POST.get('review_count', product.review_count)
            product.is_featured = 'is_featured' in request.POST
            product.is_active = 'is_active' in request.POST
            product.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('admin_products')
        except Exception as e:
            messages.error(request, f'Error: {e}')
    return render(request, 'store/admin/product_form.html', {'categories': categories, 'product': product})


@admin_required
def admin_product_delete(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted.')
    return redirect('admin_products')


@admin_required
def admin_customers(request):
    customers = User.objects.filter(is_staff=False).annotate(
        order_count=Count('orders'),
        total_spent=Sum('orders__total_amount')
    ).order_by('-date_joined')
    return render(request, 'store/admin/customers.html', {'customers': customers})


@admin_required
def admin_categories(request):
    categories = Category.objects.annotate(product_count=Count('products'))
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            name = request.POST.get('name', '').strip()
            icon = request.POST.get('icon', '🛍️')
            if name:
                Category.objects.get_or_create(name=name, defaults={'icon': icon})
                messages.success(request, f'Category "{name}" added!')
        elif action == 'delete':
            cat_id = request.POST.get('cat_id')
            Category.objects.filter(id=cat_id).delete()
            messages.success(request, 'Category deleted.')
        return redirect('admin_categories')
    return render(request, 'store/admin/categories.html', {'categories': categories})