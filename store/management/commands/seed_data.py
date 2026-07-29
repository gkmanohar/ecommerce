from django.core.management.base import BaseCommand
from store.models import Category, Product

class Command(BaseCommand):
    help = 'Seed demo data'

    def handle(self, *args, **options):
        cats = [
            ('Electronics', '📱'), ('Fashion', '👗'), ('Groceries', '🛒'),
            ('Home & Kitchen', '🏠'), ('Sports', '⚽'), ('Beauty', '💄'),
            ('Books', '📚'), ('Toys', '🧸'),
        ]
        cat_objs = {}
        for name, icon in cats:
            c, _ = Category.objects.get_or_create(name=name, defaults={'icon': icon})
            cat_objs[name] = c

        products = [
            {'name':'iPhone 15 Pro', 'category':'Electronics', 'price':99999, 'original_price':119999, 'rating':4.8, 'review_count':5420, 'brand':'Apple', 'delivery_time':'1-2 days', 'is_featured':True, 'image_url':'https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=400', 'description':'The ultimate iPhone with A17 Pro chip, titanium design, and pro camera system.'},
            {'name':'Samsung Galaxy S24', 'category':'Electronics', 'price':79999, 'original_price':89999, 'rating':4.6, 'review_count':3210, 'brand':'Samsung', 'delivery_time':'1-2 days', 'is_featured':True, 'image_url':'https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=400', 'description':'Flagship Galaxy with Galaxy AI, Snapdragon 8 Gen 3, 200MP camera.'},
            {'name':'Sony WH-1000XM5 Headphones', 'category':'Electronics', 'price':24999, 'original_price':34999, 'rating':4.9, 'review_count':8900, 'brand':'Sony', 'delivery_time':'2-3 days', 'is_featured':True, 'image_url':'https://images.unsplash.com/photo-1618366712010-f4ae9c647dcb?w=400', 'description':'Industry-leading noise cancellation with 30hr battery life.'},
            {'name':'MacBook Air M3', 'category':'Electronics', 'price':119999, 'original_price':134999, 'rating':4.9, 'review_count':2100, 'brand':'Apple', 'delivery_time':'2-3 days', 'image_url':'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400', 'description':'Supercharged by M3 chip. Up to 18 hours battery. Fanless design.'},
            {'name':'iPad Pro 12.9 inch', 'category':'Electronics', 'price':89999, 'original_price':99999, 'rating':4.7, 'review_count':1500, 'brand':'Apple', 'delivery_time':'2-3 days', 'image_url':'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=400', 'description':'Thin as ever, powerful as never. M4 chip inside.'},
            {'name':'OnePlus 12', 'category':'Electronics', 'price':64999, 'original_price':69999, 'rating':4.5, 'review_count':2800, 'brand':'OnePlus', 'delivery_time':'1-2 days', 'image_url':'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=400', 'description':'Hasselblad camera, 100W fast charging, Snapdragon 8 Gen 3.'},
            {'name':'Nike Air Max 270', 'category':'Fashion', 'price':9999, 'original_price':14999, 'rating':4.6, 'review_count':12500, 'brand':'Nike', 'delivery_time':'3-5 days', 'is_featured':True, 'image_url':'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400', 'description':'The Air Max 270 features Nike biggest heel Air unit yet for incredible comfort.'},
            {'name':'Adidas Ultraboost 23', 'category':'Fashion', 'price':12999, 'original_price':17999, 'rating':4.7, 'review_count':8700, 'brand':'Adidas', 'delivery_time':'3-5 days', 'image_url':'https://images.unsplash.com/photo-1556906781-9a412961a28c?w=400', 'description':'Run longer, run stronger with Boost cushioning technology.'},
            {'name':'Levis 501 Original Jeans', 'category':'Fashion', 'price':3999, 'original_price':5499, 'rating':4.4, 'review_count':34000, 'brand':'Levis', 'delivery_time':'3-5 days', 'image_url':'https://images.unsplash.com/photo-1542272604-787c3835535d?w=400', 'description':'The original straight fit jean, loved for generations.'},
            {'name':'Organic Mixed Nuts 1kg', 'category':'Groceries', 'price':899, 'original_price':1199, 'rating':4.3, 'review_count':2100, 'brand':'Happilo', 'delivery_time':'10 min', 'image_url':'https://images.unsplash.com/photo-1599599810694-b5b37304c041?w=400', 'description':'Premium blend of almonds, cashews, walnuts, and pistachios.'},
            {'name':'Cold Pressed Olive Oil 1L', 'category':'Groceries', 'price':649, 'original_price':899, 'rating':4.5, 'review_count':980, 'brand':'DiSano', 'delivery_time':'10 min', 'is_featured':True, 'image_url':'https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=400', 'description':'Extra virgin, first cold press, rich in polyphenols.'},
            {'name':'Dyson V15 Vacuum', 'category':'Home & Kitchen', 'price':52900, 'original_price':62900, 'rating':4.8, 'review_count':4200, 'brand':'Dyson', 'delivery_time':'2-3 days', 'is_featured':True, 'image_url':'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400', 'description':'Laser detects hidden dust. HEPA filtration. 60 min runtime.'},
            {'name':'Instant Pot Duo 7-in-1', 'category':'Home & Kitchen', 'price':8999, 'original_price':12999, 'rating':4.7, 'review_count':45000, 'brand':'Instant Pot', 'delivery_time':'2-3 days', 'image_url':'https://encrypted-tbn3.gstatic.com/shopping?q=tbn:ANd9GcR5jcwZEW78QgKHVTj0BcvFzSbQIOzsIT4V3m0ilEcIY0STReFXJkXUKzFh7mHoeUbpbfVoYByjqw-JZDWxwwm9V3sEhWrLQ6402EvHF3VQ_1nDPA50d-1sCA', 'description':'7-in-1 electric pressure cooker, slow cooker, rice cooker and more.'},
            {'name':'Yoga Mat Premium 6mm', 'category':'Sports', 'price':1299, 'original_price':1999, 'rating':4.5, 'review_count':7800, 'brand':'Boldfit', 'delivery_time':'2-3 days', 'image_url':'https://images.unsplash.com/photo-1592432678016-e910b452f9a2?w=400', 'description':'Non-slip, eco-friendly TPE material, extra thick for joint support.'},
            {'name':'Minimalist 10% Niacinamide Serum', 'category':'Beauty', 'price':599, 'original_price':799, 'rating':4.6, 'review_count':28000, 'brand':'Minimalist', 'delivery_time':'1-2 days', 'image_url':'https://images.unsplash.com/photo-1620916566398-39f1143ab7be?w=400', 'description':'Reduces blemishes and pore appearance. With zinc for sebum control.'},
            {'name':'Mamaearth Vitamin C Face Wash', 'category':'Beauty', 'price':299, 'original_price':399, 'rating':4.3, 'review_count':15000, 'brand':'Mamaearth', 'delivery_time':'1-2 days', 'image_url':'https://images.unsplash.com/photo-1556228578-8c89e6adf883?w=400', 'description':'Brightening face wash with Vitamin C and Turmeric.'},
            {'name':'Samsung Galaxy S26 Ultra 5G','category':'Electronics','price':150999,'original_price':160999,'rating':4.6,'review_count':190,'brand':'Samsung','delivery_time':'1-2 days','image_url':'https://m.media-amazon.com/images/I/71RLLn9RZxL._SL1500_.jpg','description':'Samsung Galaxy S26 Ultra 5G (Black, 12GB RAM, 512GB Storage) with Built-in Privacy Display, AI Phone, Photo Assist, Creative Studio, 200MP Camera, 5000mAh Battery and Snapdragon 8 Elite Gen 5'},
            {'name':'shawarma','category':'Home & Kitchen','price':170,'original_price':200,'rating':4.9,'review_count':10000,'brand':'snack n shake','delivery_time':'2hrs','image_url':'https://fishandmeat.hk/wp-content/uploads/2025/05/arabic-chicken-shawarma-sandwich-recipe-1747792750.jpg'}
        ]

        count = 0
        for p in products:
            cat = cat_objs[p.pop('category')]
            _, created = Product.objects.get_or_create(name=p['name'], defaults={**p, 'category': cat, 'stock': 100})
            if created:
                count += 1

        self.stdout.write(self.style.SUCCESS(f'Seeded {count} new products across {len(cats)} categories!'))
