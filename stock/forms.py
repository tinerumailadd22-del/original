from django import forms
from .models import Product
from order.models import Order,OrderItem
from django.conf import settings


class CartItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ['product', 'quantity']

    def clean_quantity(self):
        qty = self.cleaned_data['quantity']
        max_qty = getattr(settings, 'MAX_QUANTITY', 10)
        if qty > max_qty:
            raise forms.ValidationError(f"1商品あたりの注文上限は {max_qty} 個です。")
        if qty < 1:
            raise forms.ValidationError("1以上の数を入力してください。")
        return qty

class OrderCreateForm(forms.Form):
    items = forms.ModelMultipleChoiceField(
        queryset=Product.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        label="注文する商品"
    )