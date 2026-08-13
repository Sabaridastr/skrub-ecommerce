from django.urls import path
from . import views

urlpatterns = [

    # HOME
    path('', views.home, name='home'),

    # PRODUCT
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),

    # CART
    path('cart/', views.cart_view, name='cart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('update-cart/<int:product_id>/<str:action>/', views.update_cart, name='update_cart'),

    # BUY / CHECKOUT
    path('buy-now/<int:product_id>/', views.buy_now, name='buy_now'),
    path('checkout/', views.checkout, name='checkout'),

    # PAYMENT
    path('payment-verify/', views.payment_verify, name='payment_verify'),
    path('checkout-success/', views.checkout_success, name='checkout_success'),

    # CUSTOMER ORDERS
    path('my-orders/', views.my_orders, name='my_orders'),
]
