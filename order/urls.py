from django.urls import path
from . import views

app_name = 'order'

urlpatterns = [
    path('',views.OrderView.as_view(),name = 'order'),
    
    path('orderpage/',views.OrderPageView.as_view(),name = 'orderpage'),
    
    path('mypage/',views.MypageView.as_view(),name = 'mypage'),

    path('admin_order_list/', views.admin_order_list, name='admin_order_list'),

    path('order/<int:order_id>/status/<str:status>/', views.update_order_status, name='update_order_status'),

    path('order_complete/', views.order_complete, name='order_complete'),

    path('order_create/', views.order_create, name='order_create'),
    
    path('order_confirm/', views.order_confirm, name='order_confirm'),
    
    path("api/",views.order_api,name="order_api"),
]