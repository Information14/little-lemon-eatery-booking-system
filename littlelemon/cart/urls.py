from . import views
from django.urls import path, include
from cart.views import official_add_to_cart, add_to_cart, cart, update_cart

urlpatterns = [
    path('cart', cart, name='cart'),
    path('official_add_to_cart/<int:product_id>/', official_add_to_cart, name='official_add_to_cart'),
    path('add_to_cart/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('update_cart/<int:product_id>/', update_cart, name='update_cart'),
]