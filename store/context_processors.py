from django.conf import settings


def cart_count(request):
    count = 0
    try:
        if request.user.is_authenticated:
            from .models import Cart
            cart = Cart.objects.filter(user=request.user).first()
        else:
            from .models import Cart
            session_key = request.session.session_key
            cart = Cart.objects.filter(session_key=session_key).first() if session_key else None
        if cart:
            count = cart.item_count
    except Exception:
        pass
    return {'cart_count': count}


def paypal_client_id(request):
    """Make PAYPAL_CLIENT_ID available in every template."""
    return {'PAYPAL_CLIENT_ID': getattr(settings, 'PAYPAL_CLIENT_ID', '')}
