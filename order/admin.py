from django.contrib import admin
from .models import Order, OrderItem

# 注文詳細をインライン表示するためのクラス
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0  # 追加空行の数
    readonly_fields = ('subtotal',)  # 小計は自動計算

# 注文
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'order_date', 'status', 'total_amount')
    list_filter = ('status', 'order_date')
    search_fields = ('customer__username', 'customer__email')
    inlines = [OrderItemInline]
