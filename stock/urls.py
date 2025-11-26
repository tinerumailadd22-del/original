from django.urls import path
from . import views

app_name = 'stock'

urlpatterns = [
    path('',views.stock,name = 'stock'),

    path('products/', views.product_list, name='product_list'),

    path('cart/', views.cart_add, name='cart_add'),

    path('cart_detail/', views.cart_detail, name='cart_detail'),

    path("cart_remove/<int:product_id>/", views.remove_from_cart, name="cart_remove"),

]