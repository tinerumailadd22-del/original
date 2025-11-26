from django.shortcuts import render,redirect, get_object_or_404
from django.views.generic import TemplateView,ListView
from django.contrib.admin.views.decorators import staff_member_required
from .models import Product,Category
from .forms import OrderCreateForm,CartItemForm
from django.contrib.auth.decorators import login_required,user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync






def is_admin(user):
    return user.is_superuser  # 管理者かどうか

@user_passes_test(is_admin)
def stock(request):
    products = Product.objects.all()  # すべての商品を取得
    return render(request, 'stock.html', {'products': products})


def product_list(request):
    selected_category_id = request.GET.get('category')  # 選択されたカテゴリIDを取得
    categories = Category.objects.prefetch_related("product_set")
    
    if selected_category_id:
        # 選択されたカテゴリだけ取得
        categories = categories.filter(id=selected_category_id)
    
    query = request.GET.get('q', '')
    products = Product.objects.filter(is_active=True)
    if query:
        products = products.filter(name__icontains=query)

    # カテゴリごとに商品を整理
    categorized_products = {}
    for category in categories:
        categorized_products[category] = category.product_set.filter(is_active=True, name__icontains=query)
    
    return render(request, 'product_list.html', {
        "categories": categorized_products,
        "all_categories": Category.objects.all(),  # プルダウン用
        "selected_category_id": selected_category_id,
        "query": query,
    })






def cart_add(request):
    cart = request.session.get("cart", {})

    if request.method == "POST":
        products = Product.objects.all()

        for product in products:
            qty = int(request.POST.get(f"quantity_{product.id}", 0))
            if qty > 0:
                # カートに追加
                cart[str(product.id)] = cart.get(str(product.id), 0) + qty

                # 在庫を減らす
                if product.stock >= qty:
                    product.stock -= qty
                    product.save()

                    # WebSocket通知
                    channel_layer = get_channel_layer()
                    async_to_sync(channel_layer.group_send)(
                        "stock_updates",
                        {
                            "type": "stock_update",
                            "data": {"product_id": product.id, "stock": product.stock},
                        }
                    )

        request.session["cart"] = cart
        messages.success(request, "商品をカートに追加しました！")
        return redirect("stock:product_list")

    return redirect("stock:cart_detail")

def cart_detail(request):
    cart = request.session.get("cart", {})
    items = []
    total = 0


    for product_id, qty in cart.items():
        product = Product.objects.get(id=product_id)
        subtotal = int(product.price * qty)
        items.append({
            "product": product,
            "qty": qty,
            "subtotal": subtotal
        })
        total += subtotal

    return render(request, "cart_detail.html", {
        "items": items,
        "total": total
    })

def remove_from_cart(request, product_id):
    cart = request.session.get("cart", {})

    if str(product_id) in cart:
        qty = cart[str(product_id)]
        product = Product.objects.get(id=product_id)
        product.stock += qty  # 在庫を戻す
        product.save()

        # WebSocket通知
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            "stock_updates",
            {
                "type": "stock_update",
                "data": {"product_id": product.id, "stock": product.stock},
            }
        )

        del cart[str(product_id)]
        request.session["cart"] = cart

    return redirect("stock:cart_detail")