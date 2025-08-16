# cart/context_processors.py
from .models import Cart

def cart_count(request):
    if not request.user.is_authenticated:
        return {"cart_count": 0}
    try:
        cart = Cart.objects.only("id", "quantities").get(user=request.user)
        count = sum(int(v or 0) for v in cart.quantities.values())
    except Cart.DoesNotExist:
        count = 0
    return {"cart_count": count}
