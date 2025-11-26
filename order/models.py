from django.db import models
from django.contrib.auth import get_user_model
from stock.models import Product
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.conf import settings  # 上限を settings から取得する場合


# Create your models here.
 # 商品ごとの注文上限
User = get_user_model()

class Order(models.Model):
    """注文情報"""
    STATUS_CHOICES = [
        ('pending', '未処理'),
        ('processing', '処理中'),
        ('shipped', '発送済み'),
        ('completed', '完了'),
        ('cancelled', 'キャンセル'),
    ]

    customer = models.ForeignKey(
        User, on_delete=models.CASCADE, verbose_name="顧客", related_name="orders"
    )

    order_date = models.DateTimeField(default=timezone.now)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='pending'
    )
    total_amount = models.PositiveIntegerField(
        default=0
    )

    def __str__(self):
        return f"Order #{self.id} - {self.customer.username}"

    def update_total(self):
        """注文合計金額を再計算"""
        total = sum(item.subtotal() for item in self.items.all())
        self.total_amount = total
        self.save()


class OrderItem(models.Model):
    """注文詳細（商品ごとの明細）"""
    order = models.ForeignKey(
        Order, related_name='items', on_delete=models.CASCADE
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT, verbose_name="商品")
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    price = models.PositiveIntegerField(
        validators=[MinValueValidator(0)],
    )

    def subtotal(self):
        qty = self.quantity or 0
        prc = self.price or 0
        return int(qty * prc)
        
    def clean(self):
        if self.quantity > MAX_QUANTITY:
            raise ValidationError(f"1商品あたりの注文上限は {MAX_QUANTITY} 個です。")

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
