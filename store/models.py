from django.db import models
from django.contrib.auth.models import User


# ============================
# PRODUCT MODEL
# ============================
class Product(models.Model):

    CATEGORY_CHOICES = [
        ('men', 'Men'),
        ('women', 'Women'),
        ('ecoflex', 'Ecoflex'),
    ]

    name = models.CharField(max_length=200)
    price = models.PositiveIntegerField()

    image = models.ImageField(
        upload_to='products/',
        blank=True,
        null=True
    )

    description = models.TextField(blank=True)

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default='men'
    )

    def __str__(self):
        return self.name


# ============================
# PRODUCT IMAGE MODEL
# ============================
class ProductImage(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images'
    )

    image = models.ImageField(upload_to='products/')

    alt_text = models.CharField(
        max_length=200,
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.product.name} - Image {self.id}"


# ============================
# ORDER MODEL
# ============================
class Order(models.Model):

    DELIVERY_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('packed', 'Packed'),
        ('shipped', 'Shipped'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    # IMPORTANT FIELD (fix for your error)
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    full_name = models.CharField(
        max_length=100
    )

    address = models.TextField(
        default="Not Provided"
    )

    phone = models.CharField(
        max_length=20
    )

    is_paid = models.BooleanField(
        default=False
    )

    delivery_status = models.CharField(
        max_length=20,
        choices=DELIVERY_STATUS_CHOICES,
        default='pending'
    )

    razorpay_order_id = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    razorpay_payment_id = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    razorpay_signature = models.CharField(
        max_length=200,
        blank=True,
        null=True
    )

    def __str__(self):
        return f"Order #{self.id} - {self.user.username}"


# ============================
# ORDER ITEM MODEL
# ============================
class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    quantity = models.PositiveIntegerField(
        default=1
    )

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"