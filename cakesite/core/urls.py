from django.urls import path
from . import views
from .views import login_view, logout_view, register_view

urlpatterns = [
    path("", views.home, name="home"),
    path('about/', views.about, name='about'),
    path("blog/", views.blog, name="blog"),
    path('products/', views.product_list, name='products'),
    path('products/<str:category>/', views.product_category, name='product_category'),
     path('product/<int:product_id>/', views.product_detail, name='product_detail'),
     path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/add/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    path('wishlist/remove_all/', views.remove_all_wishlist, name='remove_all_wishlist'),
    path("contact/", views.contact, name="contact"),
    path('cart/', views.cart_view, name='cart'),
    path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/count/", views.cart_count_api, name="cart_count_api"),
    path("cart/clear/", views.clear_cart, name="clear_cart"),
    path("cart/remove/<int:product_id>/", views.cart_remove, name="cart_remove"),  # if you use it
    path("cart/update/<int:product_id>/", views.cart_update_quantity, name="cart_update"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("register/", register_view, name="register"),
path("payment/", views.payment_view, name="payment"),
 path('order-complete/', views.order_complete, name='order_complete'),
    ]