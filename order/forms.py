from django import forms
from .models import Product, Order,OrderItem
from django.conf import settings 


class OrderItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ['product', 'quantity']

    def clean_quantity(self):
        qty = self.cleaned_data['quantity']
        if qty > MAX_QUANTITY:
            raise forms.ValidationError(f"1商品あたりの注文上限は {MAX_QUANTITY} 個です。")
        return qty

class OrderCreateForm(forms.Form):
    items = forms.ModelMultipleChoiceField(
        queryset=Product.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        label="注文する商品"
    )