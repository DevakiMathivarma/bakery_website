from django.shortcuts import render
from django.shortcuts import render, get_list_or_404
from .models import Product
from django.contrib.auth.decorators import login_required

# Create your views here.
def home(request):
    return render(request, "home.html")
def about(request):
    return render(request, 'about.html')
def blog(request):
    return render(request, "blog.html")
# def product_list(request):
#     # Get distinct categories and counts
#     categories = Product.objects.values('category').distinct()
#     return render(request, 'products.html', {'categories': categories})
from django.db.models import Count
from django.shortcuts import render
from .models import Product

def product_list(request):
    categories = (
        Product.objects.values("category")
        .annotate(product_count=Count("id"))   # Count products per category
        .order_by("category")
    )

    # Map category → exact image file (inside /static/images/)
    category_images = {
        "Cakes": "cake1.PNG",
        "Pastries": "p1.PNG",
        "Gift Box": "g1.PNG",
        "Sweets": "s1.PNG",
        "Cookies and Biscuits": "c1.PNG",
        "Muffins & Fruit Cake": "f1.PNG",
        "Rusk": "k1.PNG",
        "Chocolates": "m1.PNG",
        "Chips": "n1.PNG",
        "Cream Roll": "r1.PNG",
        "Breads": "b1.PNG",
        "Sevories": "v1.PNG",
    }

    for cat in categories:
        cat["image"] = category_images.get(cat["category"], "default.PNG")

    return render(request, "products.html", {"categories": categories})


def product_category(request, category):
    # Get products in a specific category
    products = get_list_or_404(Product, category__iexact=category)
    return render(request, 'product_category.html', {
        'category': category,
        'products': products
    })
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Product

def add_to_wishlist(request, product_id):
    wishlist = request.session.get('wishlist', [])
    if product_id not in wishlist:
        wishlist.append(product_id)
        request.session['wishlist'] = wishlist
        messages.success(request, "Added to wishlist!")
    else:
        messages.info(request, "This product is already in wishlist.")
    return redirect('wishlist')

def wishlist_view(request):
    wishlist_ids = request.session.get('wishlist', [])
    products = Product.objects.filter(id__in=wishlist_ids)
    return render(request, 'wishlist.html', {'products': products})

def remove_from_wishlist(request, product_id):
    wishlist = request.session.get('wishlist', [])
    if product_id in wishlist:
        wishlist.remove(product_id)
        request.session['wishlist'] = wishlist
        messages.success(request, "Removed from wishlist!")
    return redirect('wishlist')
def remove_all_wishlist(request):
    request.session['wishlist'] = []
    messages.success(request, "All products removed from wishlist!")
    return redirect('wishlist')
# core/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ContactForm
from .models import ContactMessage

def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Message sent!")
            return redirect("contact")
        else:
            messages.error(request, "Please correct the errors and try again.")
    else:
        form = ContactForm()
    return render(request, "contact.html", {"form": form})

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart, _ = Cart.objects.get_or_create(user=request.user)

    # get saved quantity if product is already in cart
    product_quantity = cart.quantities.get(str(product.id), 1)
    print(product_quantity)
    # Prepare the weight list in Python, not in template
    weight_options = ["0.5", "1", "2", "3", "4", "5"]

    related_products = Product.objects.filter(
        category=product.category
    ).exclude(id=product.id)[:3]

    return render(request, 'product_detail.html', {
        'product': product,
        'weight_options': weight_options,
        'related_products': related_products,
                "product_quantity": product_quantity,

    })

from django.shortcuts import render, redirect

from django.shortcuts import render
from .models import Cart, Product

# core/views.py
@login_required
def cart_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)

    cart_items = []
    total_price = 0

    for product in cart.products.all():
        pid = str(product.id)
        qty = int(cart.quantities.get(pid, 1))
        item_total = product.price_per_kg * qty

        cart_items.append({
            "id": product.id,
            "name": product.name,
            "image": product.image_path or "",
            "quantity": qty,
            "price": product.price_per_kg,
            "item_total": item_total,
        })
        total_price += item_total

    total_items = sum(i["quantity"] for i in cart_items)

    return render(request, "cart.html", {
        "cart_items": cart_items,
        "total_items": total_items,
        "total_price": total_price,
    })



def update_qty(request, product_id, op):
    cart = request.session.get('cart', {})
    pid = str(product_id)
    if pid in cart:
        if op == 'increase':
            cart[pid]['quantity'] += 1
        elif op == 'decrease' and cart[pid]['quantity'] > 1:
            cart[pid]['quantity'] -= 1
    request.session['cart'] = cart
    return redirect('cart')


def remove_item(request, product_id):
    cart = request.session.get('cart', {})
    pid = str(product_id)
    if pid in cart:
        cart.pop(pid)
    request.session['cart'] = cart
    return redirect('cart')



# cart/views.py
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from .models import Cart, Order

def _get_user_cart(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    return cart

@login_required
@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    cart = _get_user_cart(request)
    try:
        qty = int(request.POST.get("qty", 1))
    except (TypeError, ValueError):
        return HttpResponseBadRequest("Invalid qty")
    cart.set_qty(product.id, qty)   # <-- replace instead of always adding
    return JsonResponse({"success": True, "cart_count": cart.total_items()})

@login_required
@require_POST
def update_cart_qty(request, product_id):
    get_object_or_404(Product, pk=product_id)
    cart = _get_user_cart(request)
    try:
        qty = int(request.POST.get("qty", 1))
        if qty < 1:
            return HttpResponseBadRequest("qty must be >= 1")
    except (TypeError, ValueError):
        return HttpResponseBadRequest("Invalid qty")
    cart.set_qty(product_id, qty)
    return JsonResponse({"success": True, "cart_count": cart.total_items()})

@login_required
@require_POST
def remove_from_cart(request, product_id):
    cart = _get_user_cart(request)
    cart.remove(product_id)
    return JsonResponse({"success": True, "cart_count": cart.total_items()})

@login_required
def cart_count_api(request):
    cart = _get_user_cart(request)
    return JsonResponse({"cart_count": cart.total_items()})

@login_required
@require_POST
def clear_cart(request):
    cart = _get_user_cart(request)
    cart.clear()
    return JsonResponse({"success": True, "cart_count": 0})

@login_required
@require_POST
def checkout(request):
    cart = _get_user_cart(request)
    if cart.total_items() == 0:
        return HttpResponseBadRequest("Cart is empty")

    name = (request.POST.get("customer_name") or request.user.get_username()).strip()
    phone = request.POST.get("phone", "")
    address = request.POST.get("address", "")
    notes = request.POST.get("notes", "")

    order = Order.objects.create(
        user=request.user,
        status="pending",
        customer_name=name, phone=phone, address=address, notes=notes,
    )
    # snapshot products & quantities
    order.products.set(cart.products.all())
    order.quantities = dict(cart.quantities)
    order.recompute_totals()
    order.save(update_fields=["quantities", "subtotal", "grand_total"])

    # clear cart
    cart.clear()

    return JsonResponse({
        "success": True,
        "order_id": order.id,
        "subtotal": str(order.subtotal),
        "delivery_fee": str(order.delivery_fee),
        "grand_total": str(order.grand_total),
    })

# core/views.py
import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from .models import Cart, Product  # adjust imports

@login_required
@require_POST
def cart_update_quantity(request, product_id):
    cart, _ = Cart.objects.get_or_create(user=request.user)

    # Parse JSON body: {"quantity": 3}
    try:
        data = json.loads(request.body or "{}")
        qty = int(data.get("quantity", 1))
    except (ValueError, TypeError, json.JSONDecodeError):
        qty = 1
    qty = max(1, qty)

    # Ensure product is in this cart
    if not cart.products.filter(id=product_id).exists():
        return JsonResponse({"success": False, "error": "Product not in cart"}, status=400)

    pid = str(product_id)
    cart.quantities[pid] = qty
    cart.save()

    # Recompute totals
    total_items = sum(cart.quantities.get(str(p.id), 1) for p in cart.products.all())
    total_price = sum(p.price_per_kg * cart.quantities.get(str(p.id), 1) for p in cart.products.all())

    return JsonResponse({
        "success": True,
        "cart_count": total_items,
        "total_price": float(total_price),
        "product_id": product_id,
        "quantity": qty,
    })
# core/views.py
import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required

from .models import Cart  # and Product if you need it

@login_required
@require_POST
def cart_remove(request, product_id):
    """Remove one product from the user's cart."""
    cart, _ = Cart.objects.get_or_create(user=request.user)

    # If product isn’t in cart, return an error
    if not cart.products.filter(id=product_id).exists():
        return JsonResponse({"success": False, "error": "Product not in cart"}, status=400)

    # Remove from M2M and quantities dict
    cart.products.remove(product_id)
    cart.quantities.pop(str(product_id), None)
    cart.save()

    # Recompute totals for badge/summary
    total_items = sum(cart.quantities.get(str(p.id), 1) for p in cart.products.all())
    total_price = sum(p.price_per_kg * cart.quantities.get(str(p.id), 1) for p in cart.products.all())

    return JsonResponse({
        "success": True,
        "cart_count": total_items,
        "total_price": float(total_price),
        "removed_id": product_id,
    })
# core/views.py
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import redirect
from .models import Cart

@login_required
@require_POST
def cart_update_quantity(request, product_id):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    pid = str(product_id)

    # current saved quantity
    current = int(cart.quantities.get(pid, 1))

    op = request.POST.get("op")           # "inc" | "dec" | "set"
    qty_raw = request.POST.get("qty")     # when number input changes

    if op == "inc":
        new_qty = current + 1
    elif op == "dec":
        new_qty = max(1, current - 1)
    else:
        # set from number field
        try:
            new_qty = max(1, int(qty_raw))
        except (TypeError, ValueError):
            new_qty = current

    cart.quantities[pid] = new_qty
    cart.save()

    # Full page reload of cart
    return redirect("cart")


# login/register
# core/views.py
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .forms import LoginForm, RegisterForm

def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")  # change if you have a different home name
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            # authenticate with email-as-username
            user = form.get_user()
            login(request, user)
            messages.success(request, "Welcome back!")
            return redirect(request.GET.get("next") or "home")
        messages.error(request, "Invalid credentials. Please try again.")
    return render(request, "login.html", {"form": form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("login")

def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created!")
            return redirect("home")
        messages.error(request, "Please fix the errors and try again.")
    return render(request, "register.html", {"form": form})
# core/views.py
# core/views.py
from decimal import Decimal, ROUND_HALF_UP
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Cart

@login_required
def payment_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)

    items = []
    total_price = Decimal('0')
    total_items = 0

    for p in cart.products.all():
        qty = int(cart.quantities.get(str(p.id), 1))
        line_total = (p.price_per_kg * qty)              # price_per_kg is Decimal
        items.append({
            "id": p.id, "name": p.name, "qty": qty,
            "price": p.price_per_kg, "line_total": line_total,
        })
        total_price += line_total
        total_items += qty

    # --- use Decimal for everything below ---
    discount_pct = Decimal('15')                         # 15%
    discount_amt = (total_price * discount_pct / Decimal('100')).quantize(
        Decimal('0.01'), rounding=ROUND_HALF_UP
    )

    delivery_fee = Decimal('40.00')
    gst          = Decimal('35.00')

    grand_total = (total_price - discount_amt + delivery_fee + gst).quantize(
        Decimal('0.01'), rounding=ROUND_HALF_UP
    )

    ctx = {
        "items": items,
        "total_items": total_items,
        "total_price": total_price,      # Decimals
        "discount_pct": discount_pct,    # Decimal
        "discount_amt": discount_amt,
        "delivery_fee": delivery_fee,
        "gst": gst,
        "grand_total": grand_total,
    }
    return render(request, "payment.html", ctx)
def order_complete(request):
        # Clear the user's cart from DB
    try:
        cart = Cart.objects.get(user=request.user)
        cart.items = []   # empty items list
        cart.save()
    except Cart.DoesNotExist:
        pass  # no cart found, nothing to clear
    # Example: In real code, you'd get the order ID from the DB or session
    context = {
        'order_id': 'OCD1232'
    }
    return render(request, 'orders.html', context)