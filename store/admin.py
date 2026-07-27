from django.contrib import admin
from .models import Category, Product, Cart, CartItem, Order, OrderItem, Wishlist

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'slug']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'original_price', 'stock', 'is_featured', 'is_active']
    list_filter = ['category', 'is_featured', 'is_active']
    search_fields = ['name', 'brand']
    list_editable = ['price', 'is_featured', 'is_active']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display  = ['id', 'user', 'status', 'payment_method', 'is_paid', 'total_amount', 'paypal_order_id', 'created_at']
    list_filter   = ['status', 'payment_method', 'is_paid']
    search_fields = ['user__username', 'paypal_order_id']
    list_editable = ['status']
    readonly_fields = ['paypal_order_id', 'is_paid']

admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Wishlist)
