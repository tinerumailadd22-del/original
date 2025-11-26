from django.shortcuts import render, redirect
from django.utils.deprecation import MiddlewareMixin
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.core.cache import cache
from django.contrib.auth.models import User
from django.contrib.auth import get_user_model
from django_redis import get_redis_connection
from .utils import set_user_online


User = get_user_model()


class ActiveUserMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if request.user.is_authenticated:
            set_user_online(request.user)

        return None  # ページ遷移させずに次の処理へ

            
    
