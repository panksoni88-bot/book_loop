from django.contrib import admin
from .models import ExchangeRequest


@admin.register(ExchangeRequest)
class ExchangeRequestAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'requester',
        'receiver',
        'requested_book',
        'offered_book',
        'status',
        'created_at'
    )

    search_fields = (
        'requester__username',
        'receiver__username',
        'requested_book__title',
        'offered_book__title'
    )

    list_filter = ('status', 'created_at')