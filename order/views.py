from django.views.generic import TemplateView,ListView
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from .models import Order,OrderItem
from stock.models import Product
from .forms import OrderCreateForm
from stock.forms import CartItemForm
from django.contrib.auth.decorators import login_required
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.http import JsonResponse


def order_api(request):
    products = Product.objects.all()
    data = [{"id": p.id, "name": p.name, "quantity": p.stock} for p in products]
    return JsonResponse({"products": data})

# Create your views here.
class OrderView(TemplateView):
    template_name = 'order.html'

class MypageView(ListView):
    template_name = 'mypage.html'
    paginate_by = 9
    context_object_name = 'orders' 
    
    def get_queryset(self):
        
        return Order.objects.filter(customer=self.request.user).order_by('-order_date')

        
class OrderPageView(TemplateView):
    template_name = 'orderpage.html'

def product_list(request):
    # 注文可能な商品だけを取得
    products = Product.objects.filter(is_active=True)
    return render(request, 'order/product_list.html', {'products': products})

@staff_member_required
def admin_order_list(request):
    # 注文と注文詳細をまとめて取得
    orders = Order.objects.prefetch_related('items__product', 'customer').all().order_by('-order_date')
    return render(request, 'admin_order_list.html', {'orders': orders})


def update_order_status(request, order_id, new_status):
    order = get_object_or_404(Order, id=order_id)
    old_status = order.status
    
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        "order_updates",
        {
            "type": "order_update",
            "data": {"order_id": order.id, "new_status": new_status}
        }
    )
    
    for item in order.items.all():
        product = item.product
        if old_status != "completed" and new_status == "completed":
            if product.stock < item.quantity:
                return HttpResponse("在庫不足で完了にできません", status=400)
            product.stock -= item.quantity
        elif old_status == "completed" and new_status in ["cancelled", "processing"]:
            product.stock += item.quantity
        product.save()

        


    order.status = new_status
    order.save()

    return redirect('order:admin_order_list')



def cart_update(request, product_id):
    product = Product.objects.get(id=product_id)
    if request.method == 'POST':
        form = CartItemForm(request.POST)
        if form.is_valid():
            qty = form.cleaned_data['quantity']
            cart = request.session.get('cart', {})
            cart[str(product.id)] = qty
            request.session['cart'] = cart
            return redirect('stock:cart_detail')
    else:
        form = CartItemForm(initial={'quantity': request.session.get('cart', {}).get(str(product.id), 1)})
    
    return render(request, 'cart_detail.html', {'form': form, 'product': product})

@login_required
def order_create(request):
    if request.method == 'POST':
        form = OrderCreateForm(request.POST)

        if form.is_valid():
            items = form.cleaned_data['items']
            total = sum(item.price for item in items)

            order = Order.objects.create(
                customer=request.user,
                total_amount=total,
            )
            order.items.set(items)

            return redirect('order:order_complete')

    else:
        form = OrderCreateForm()

    return render(request, 'order_create.html', {'form': form})


def order_complete(request):
    return render(request, 'order_complete.html')


def order_confirm(request):
    cart = request.session.get("cart", {})
    items = []
    total = 0

    for product_id, qty in cart.items():
        product = Product.objects.get(id=product_id)
        subtotal = product.price * qty
        items.append({
            "product": product,
            "qty": qty,
            "subtotal": subtotal
        })
        total += subtotal

    if request.method == "POST":
        # 注文確定
        order = Order.objects.create(
            customer=request.user,
            total_amount=total,
        )

        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item["product"],
                quantity=item["qty"],
                price=item["product"].price,
            )
        
        #在庫を減らす
        #product.stock -= item['qty']
        #product.save()

        # カートの削除
        request.session["cart"] = {}

        return redirect("order:order_complete")

    return render(request, "order_confirm.html", {
        "items": items,
        "total": total
    })
