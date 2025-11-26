from django.db import models
from accounts.models import CustomUser
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
# Create your models here.

user = get_user_model()

class Category(models.Model):
    name = models.CharField(
        verbose_name = 'カテゴリ',
        max_length = 50,
    )

    def __str__(self):
        return self.name

class Product(models.Model):

    name = models.CharField(
        verbose_name = '商品名',
        max_length = 50
    )

    comment = models.TextField(
        verbose_name = '商品説明',
    )

    price = models.PositiveIntegerField(
          validators=[MinValueValidator(0)],
    )

    sku = models.CharField(
        max_length=50,
        verbose_name='商品識別用コード',
    )

    category = models.ForeignKey(
        Category,
        verbose_name = 'カテゴリ',
        on_delete = models.PROTECT
    )

    stock = models.PositiveIntegerField(
        default=0,
        verbose_name='在庫数',
    )

    min_stock_level = models.IntegerField(
        default=0,
        verbose_name='最小在庫数',
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='登録日時',
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='更新日時',
    )
    
    is_active = models.BooleanField(
        default=True,
    ) 

    def __str__(self):

        return self.name

class StockTransaction(models.Model):
    IN = 'IN'
    OUT = 'OUT'
    TRANSACTION_CHOICES = [
        (IN,'入庫'),
        (OUT,'出庫')
    ]
    
    product = models.ForeignKey(Product,on_delete=models.CASCADE,verbose_name='商品')
    quantity = models.PositiveIntegerField(verbose_name='入出庫数')
    transaction_type = models.CharField(max_length=3,choices=TRANSACTION_CHOICES,verbose_name='取引タイプ(IN or OUT)')
    note = models.TextField(blank=True,null=True,verbose_name='備考')
    last_updated = models.DateTimeField(auto_now=True,verbose_name='最終更新日')
    
    def __str__(self):
        return f"{self.product.name} - {self.quantity} ({self. transaction_type})"

#https://qiita.com/tomo0227/items/d38ebffae0e81eb58152を参考にmodel作成