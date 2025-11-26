from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import TemplateView,DetailView
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from order.models import Order
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from stock.models import Product
from django.core.mail import send_mail
from django.conf import settings
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync


@login_required
def update_stock(request, product_id, change):
    product = get_object_or_404(Product, id=product_id)
    product.stock += change
    product.save()

    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        "stock_updates",
        {
            "type": "stock_update",
            "data": {"product_id": product.id, "new_stock": product.stock}
        }
    )

        # メッセージ
    if change > 0:
        messages.success(request, f"{product.name} を {change} 個入庫しました")
    else:
        messages.warning(request, f"{product.name} を {-change} 個出庫しました")

        # 在庫が閾値以下ならメール通知
    if product.stock <= LOW_STOCK_THRESHOLD:
        subject = f"[在庫警告] {product.name} の在庫が少なくなっています"
        message = f"{product.name} の在庫が {product.stock} 個になりました。補充を検討してください。"
        send_mail(
            subject,
            message,
            'kadaimail@o-hara.com',
            settings.ADMIN_EMAILS,
            fail_silently=True,
        )

    return redirect("stockadmin:inventory_list")

# Create your views here.
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'stockadmin.html', {'order': order})

@login_required
def inventory_list(request):
    if not request.user.is_superuser:
        return redirect("order:order")  # 一般ユーザーはアクセス禁止
    
    products = Product.objects.all()
    return render(request, "inventory_list.html", {"products": products})

