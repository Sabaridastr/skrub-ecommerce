from .models import Order

def user_orders(request):
    if request.user.is_authenticated:
        return {'user_orders': Order.objects.filter(user=request.user)}
    return {'user_orders': []}
