from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.apps import apps
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

channel_layer = get_channel_layer()

def notify_model_change(instance, action):
    model_name = instance._meta.model_name
    async_to_sync(channel_layer.group_send)(
        f"{model_name}_updates",
        {
            "type": "model_update",
            "data": {
                "action": action,  # 'create', 'update', 'delete'
                "model": model_name,
                "id": instance.id,
                "fields": {f.name: getattr(instance, f.name) for f in instance._meta.fields}
            }
        }
    )

# すべてのモデルにシグナル登録
for model in apps.get_models():
    @receiver(post_save, sender=model)
    def model_saved(sender, instance, created, **kwargs):
        notify_model_change(instance, "create" if created else "update")

    @receiver(post_delete, sender=model)
    def model_deleted(sender, instance, **kwargs):
        notify_model_change(instance, "delete")
