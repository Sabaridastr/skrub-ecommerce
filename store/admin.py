from django.contrib import admin
from .models import Product, ProductImage, Order, OrderItem


# ============================
# PRODUCT IMAGE INLINE
# ============================
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


# ============================
# PRODUCT ADMIN
# ============================
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price')
    search_fields = ('name',)
    ordering = ('id',)
    inlines = [ProductImageInline]


# ============================
# ORDER ITEM INLINE (inside Order)
# ============================
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity')


# ============================
# ORDER ADMIN (WITH STATUS ACTIONS)
# ============================
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'is_paid',
        'delivery_status',
        'created_at',
    )
    list_filter = (
        'is_paid',
        'delivery_status',
        'created_at',
    )
    search_fields = ('user__username', 'id')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
    inlines = [OrderItemInline]

    actions = [
        'mark_pending',
        'mark_packed',
        'mark_shipped',
        'mark_out_for_delivery',
        'mark_delivered',
    ]

    def mark_pending(self, request, queryset):
        queryset.update(delivery_status='pending')
    mark_pending.short_description = "Mark as Pending"

    def mark_packed(self, request, queryset):
        queryset.update(delivery_status='packed')
    mark_packed.short_description = "Mark as Packed"

    def mark_shipped(self, request, queryset):
        queryset.update(delivery_status='shipped')
    mark_shipped.short_description = "Mark as Shipped"

    def mark_out_for_delivery(self, request, queryset):
        queryset.update(delivery_status='out_for_delivery')
    mark_out_for_delivery.short_description = "Mark as Out for Delivery"

    def mark_delivered(self, request, queryset):
        queryset.update(delivery_status='delivered')
    mark_delivered.short_description = "Mark as Delivered"


# ============================
# ORDER ITEM ADMIN
# ============================
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity')
    search_fields = ('order__id', 'product__name')


# ============================
# PRODUCT IMAGE ADMIN
# ============================
@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'image', 'alt_text')
    search_fields = ('product__name',)
