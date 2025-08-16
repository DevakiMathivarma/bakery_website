from decimal import Decimal
from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator

User = settings.AUTH_USER_MODEL


# ---------- Product ----------
class Product(models.Model):
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=80)

    # Pricing: "From ₹600 per kg"
    price_per_kg = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))]
    )
    original_price_per_kg = models.DecimalField(
        max_digits=10, decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))]
    )

    # Details
    description = models.TextField(help_text="3–5 lines about the cake.")
    nutrition = models.TextField(blank=True)
    ingredients = models.TextField(blank=True)
    allergies = models.TextField(blank=True)

    # Stock & weight
    weight_kg = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=Decimal("1.00"),
        validators=[MinValueValidator(Decimal("0.10"))]
    )
    quantity_in_stock = models.PositiveIntegerField(default=0)

    # Wishlist (global flag – usually per user)
    is_wishlisted = models.BooleanField(default=False)
    image_path = models.CharField(max_length=255, blank=True, null=True)  # Path

    def __str__(self):
        return self.name

    def price_for_weight(self, weight_kg: float | Decimal) -> Decimal:
        w = Decimal(str(weight_kg))
        return (self.price_per_kg * w).quantize(Decimal("0.01"))


# ---------- Cart ----------
# models.py
from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    products = models.ManyToManyField(Product, blank=True)
    # NEW: per-user quantities: { "12": 3, "26": 1 }
    quantities = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart ({self.user or 'Guest'})"

    def total_items(self):
        # total quantity across all products in this user's cart
        return sum(int(v or 0) for v in self.quantities.values())

    # helpers
    def add(self, product_id: int, qty: int = 1):
        qty = max(int(qty or 1), 1)
        self.products.add(product_id)               # ensure membership
        key = str(product_id)
        self.quantities[key] = int(self.quantities.get(key, 0)) + qty
        self.save(update_fields=["quantities"])

    def set_qty(self, product_id: int, qty: int):
        qty = max(int(qty or 1), 1)
        self.products.add(product_id)
        self.quantities[str(product_id)] = qty
        self.save(update_fields=["quantities"])

    def remove(self, product_id: int):
        key = str(product_id)
        self.products.remove(product_id)
        if key in self.quantities:
            self.quantities.pop(key)
            self.save(update_fields=["quantities"])

    def clear(self):
        self.products.clear()
        self.quantities = {}
        self.save(update_fields=["quantities"])


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    products = models.ManyToManyField(Product, blank=True)
    # NEW: snapshot quantities at checkout
    quantities = models.JSONField(default=dict, blank=True)

    status = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    grand_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    customer_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Order #{self.pk or '—'}"

    def _unit_price(self, p: Product):
        # lock to your real price field
        return getattr(p, "price_per_kg", getattr(p, "price", Decimal("0.00")))

    def recompute_totals(self):
        total = Decimal("0.00")
        for p in self.products.all():
            q = int(self.quantities.get(str(p.id), 0) or 0)
            if q > 0:
                total += Decimal(self._unit_price(p)) * q
        self.subtotal = total
        self.grand_total = self.subtotal + self.delivery_fee
        return self.grand_total

# core/models.py
from django.db import models
from django.core.validators import RegexValidator, EmailValidator

only_letters = RegexValidator(
    regex=r"^[A-Za-z ]+$",
    message="Only letters and spaces are allowed."
)

only_digits = RegexValidator(
    regex=r"^[0-9]{10,15}$",
    message="Enter a valid phone number (10–15 digits)."
)

class ContactMessage(models.Model):
    name = models.CharField(max_length=80, validators=[only_letters])
    email = models.EmailField(validators=[EmailValidator()])
    phone = models.CharField(max_length=15, validators=[only_digits])
    subject = models.CharField(max_length=120, validators=[only_letters])
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} • {self.subject}"

