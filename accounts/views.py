from django.shortcuts import render, redirect
from django.views.generic import CreateView,TemplateView
from .forms import CustomUserCreationForm
from django.urls import reverse_lazy
from django.contrib.auth import authenticate, login, logout,get_user_model
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from django.contrib.auth.models import User
from django.utils import timezone
from .models import CustomUser
from django.http import JsonResponse
from .utils import get_online_users  
from accounts.middleware import ActiveUserMiddleware



User = get_user_model()


def admin_dashboard(request):
    online_users = get_online_users()
    return render(request, 'admin_dashboard.html', {"online_users": online_users})

def online_users_api(request):
    users = get_online_users()
    data = [{"id": u.id, "username": u.username} for u in users]
    return JsonResponse({"online_users": data})


def mypage(request):
    orders = request.user.orders.all()  # 既存の注文履歴取得
    online_users = get_online_users()
    return render(request, "admin_dashboard.html", {"orders": orders, "online_users": online_users})


class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'signup.html'
    success_url  = reverse_lazy('accounts:signup_success')

    def form_valid(self,form):
        user = form.save()
        self.object = user

        return super().form_valid(form)

class SignUpSuccessView(TemplateView):
    template_name = 'signup_success.html'

# 管理者専用チェック
def is_admin(user):
    return user.is_staff

@user_passes_test(is_admin, login_url='admin_login')
def create_superuser_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            messages.error(request, "このユーザー名はすでに存在します。")
        else:
            User.objects.create_superuser(username=username, email=email, password=password)
            messages.success(request, f"スーパーユーザー {username} を作成しました。")
            return redirect("accounts:admin_dashboard")


    return render(request, "create_superuser.html")
    


# 管理者ログイン
def admin_login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('accounts:admin_dashboard')
        else:
            messages.error(request, "管理者権限がないか、認証に失敗しました。")
    return render(request, 'admin_login.html')


# 管理者ログアウト
@user_passes_test(is_admin, login_url='accounts:admin_login')
def admin_logout(request):
    logout(request)
    return redirect('accounts:admin_login')


def custom_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.POST.get('next', '/')
            return redirect(next_url)
        else:
            # エラー処理
            ...
    ...
