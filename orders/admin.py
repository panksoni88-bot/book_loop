from django.contrib import admin
from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'buyer',
        'seller',
        'book',
        'total_price',
        'status',
        'order_date'
    )

    search_fields = (
        'buyer__username',
        'seller__username',
        'book__title'
    )

    list_filter = ('status', 'order_date')