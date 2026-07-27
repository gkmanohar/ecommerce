from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('products/', views.product_list, name='product_list'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('order/success/<int:order_id>/', views.order_success, name='order_success'),
    path('orders/', views.orders, name='orders'),
    # PayPal sandbox endpoints
    path('paypal/create-order/',                views.paypal_create_order,  name='paypal_create_order'),
    path('paypal/capture/<str:paypal_order_id>/', views.paypal_capture_order, name='paypal_capture_order'),
    path('wishlist/', views.wishlist, name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist, name='toggle_wishlist'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),

    # ── Product Admin (superuser only) ─────────────────────────────────────
    path('product-admin/',                             views.admin_products,        name='admin_products'),
    path('product-admin/add/',                         views.admin_product_add,     name='admin_product_add'),
    path('product-admin/edit/<int:product_id>/',       views.admin_product_edit,    name='admin_product_edit'),
    path('product-admin/delete/<int:product_id>/',     views.admin_product_delete,  name='admin_product_delete'),
    path('product-admin/toggle/<int:product_id>/',     views.admin_product_toggle,  name='admin_product_toggle'),
    path('product-admin/featured/<int:product_id>/',   views.admin_product_featured,name='admin_product_featured'),
]
