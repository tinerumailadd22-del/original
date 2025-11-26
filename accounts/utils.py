# stock/utils.py
from django.core.cache import cache
from django.contrib.auth import get_user_model
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

User = get_user_model()
ONLINE_TIMEOUT = 30  # 秒単位。ここでは30秒

def set_user_online(user):
    """ユーザーをオンライン扱いにしてキャッシュを更新"""
    cache.set(f"online_{user.id}", True, ONLINE_TIMEOUT)

    online_list = cache.get("online_user_ids", [])
    if user.id not in online_list:
        online_list.append(user.id)
    cache.set("online_user_ids", online_list, ONLINE_TIMEOUT)

    # WebSocketでオンラインユーザー更新通知を送る場合
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        "online_users",
        {
            "type": "online_users_update",
            "data": {"online_users": online_list}
        }
    )

def get_online_users():
    """現在オンラインのユーザーを返す"""
    user_ids = cache.get("online_user_ids", [])

    # 実際にオンラインか確認して有効IDだけ残す
    valid_ids = [uid for uid in user_ids if cache.get(f"online_{uid}")]
    cache.set("online_user_ids", valid_ids, ONLINE_TIMEOUT)

    return User.objects.filter(id__in=valid_ids)
