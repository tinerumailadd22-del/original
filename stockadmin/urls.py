from django.urls import path
from . import views

app_name = 'stockadmin'

urlpatterns = [
    path('stockadmin/<int:order_id>/',views.order_detail,name = 'stockadmin'),

    path("inventory/", views.inventory_list, name="inventory_list"),
    
    path("inventory/update/<int:product_id>/", views.update_stock, name="update_stock"),
]