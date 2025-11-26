from django.contrib import admin
from .models import Category, Product, StockTransaction

# カテゴリ
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)

# 商品
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'sku', 'category', 'price', 'stock')
    list_filter = ('category',)
    search_fields = ('name', 'sku')

# 在庫取引
@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'transaction_type', 'quantity', 'last_updated')
    list_filter = ('transaction_type',)

