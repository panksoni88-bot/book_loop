from django.contrib import admin
from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'sender',
        'receiver',
        'sent_at',
        'is_read'
    )

    search_fields = (
        'sender__username',
        'receiver__username',
        'message'
    )

    list_filter = ('is_read', 'sent_at')