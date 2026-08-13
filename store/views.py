from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt

from .models import Product, ProductImage, Order, OrderItem

# Safe Razorpay import
try:
    import razorpay
except ImportError:
    razorpay = None


# =========================
# HOME
# =========================
def home(request):
    products = Product.objects.all()
    return render(request, 'store/home.html', {'products': products})


# =========================
# PRODUCT DETAIL
# =========================
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product_images = ProductImage.objects.filter(product=product)

    return render(request, 'store/product_detail.html', {
        'product': product,
        'product_images': product_images,
    })


# =========================
# ADD TO CART
# =========================
def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    pid = str(product_id)

    cart[pid] = cart.get(pid, 0) + 1
    request.session['cart'] = cart

    return redirect('cart')


# =========================
# CART VIEW
# =========================
def cart_view(request):
    cart = request.session.get('cart', {})
    products = []
    total = 0

    for pid, qty in cart.items():
        product = get_object_or_404(Product, id=int(pid))
        product.qty = qty
        product.subtotal = product.price * qty
        total += product.subtotal
        products.append(product)

    return render(request, 'store/cart.html', {
        'products': products,
        'total': total
    })


# =========================
# UPDATE CART
# =========================
def update_cart(request, product_id, action):
    cart = request.session.get('cart', {})
    pid = str(product_id)

    if action == 'increase':
        cart[pid] = cart.get(pid, 0) + 1

    elif action == 'decrease' and pid in cart:
        cart[pid] -= 1
        if cart[pid] <= 0:
            del cart[pid]

    elif action == 'remove' and pid in cart:
        del cart[pid]

    request.session['cart'] = cart

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'success': True})

    return redirect('cart')


# =========================
# BUY NOW
# =========================
@login_required(login_url='login')
def buy_now(request, product_id):
    request.session['cart'] = {str(product_id): 1}
    return redirect('checkout')


# =========================
# CHECKOUT
# =========================
@login_required(login_url='login')
def checkout(request):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('home')

    products = []
    total = 0

    for pid, qty in cart.items():
        product = get_object_or_404(Product, id=int(pid))
        product.qty = qty
        product.subtotal = product.price * qty
        total += product.subtotal
        products.append(product)

    # ---------------- Razorpay Setup ----------------
    razorpay_order = None
    razorpay_key = None
    error_message = None

    if razorpay and settings.RAZORPAY_KEY_ID:
        try:
            client = razorpay.Client(
                auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
            )

            razorpay_order = client.order.create({
                'amount': int(total * 100),
                'currency': 'INR',
                'payment_capture': 1
            })

            razorpay_key = settings.RAZORPAY_KEY_ID

        except Exception:
            error_message = "Payment temporarily unavailable."

    # ---------------- Save Order ----------------
    if request.method == "POST":
        order = Order.objects.create(
            user=request.user,
            full_name=request.POST.get('name'),
            address=request.POST.get('address'),
            phone=request.POST.get('phone'),
            total_amount=total
        )

        for product in products:
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=product.qty
            )

        request.session['cart'] = {}
        return redirect('checkout_success')

    return render(request, 'store/checkout.html', {
        'products': products,
        'total': total,
        'razorpay_order': razorpay_order,
        'razorpay_key': razorpay_key,
        'error_message': error_message
    })


# =========================
# PAYMENT VERIFY
# =========================
@csrf_exempt
@login_required(login_url='login')
def payment_verify(request):
    if request.method == "POST" and razorpay:
        try:
            client = razorpay.Client(
                auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
            )

            client.utility.verify_payment_signature({
                'razorpay_order_id': request.POST.get('razorpay_order_id'),
                'razorpay_payment_id': request.POST.get('razorpay_payment_id'),
                'razorpay_signature': request.POST.get('razorpay_signature'),
            })

            order = Order.objects.filter(user=request.user).last()
            order.is_paid = True
            order.save()

            return redirect('checkout_success')

        except Exception:
            return redirect('checkout')

    return redirect('home')


# =========================
# CHECKOUT SUCCESS
# =========================
@login_required(login_url='login')
def checkout_success(request):
    return render(request, 'store/checkout_success.html')


# =========================
# MY ORDERS
# =========================
@login_required(login_url='login')
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/my_orders.html', {
        'orders': orders
    })
