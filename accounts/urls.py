from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

app_name = 'accounts'

urlpatterns = [
    path('signup/',views.SignUpView.as_view(),name = 'signup'),
    
    path('signup_success/',views.SignUpSuccessView.as_view(),name = 'signup_success'),

    path('login/',auth_views.LoginView.as_view(template_name = 'login.html'),name = 'login'),

    path('logout/',auth_views.LogoutView.as_view(template_name = 'logout.html'),name = 'logout'),

    path('admin_login/', views.admin_login, name='admin_login'),

    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    path('create_superuser/', views.create_superuser_view, name='create_superuser'),

    path('api/online_users/', views.online_users_api, name='online_users_api'),

]