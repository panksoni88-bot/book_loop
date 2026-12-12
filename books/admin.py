from django.contrib import admin
from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'author',
        'seller',
        'category',
        'price',
        'condition',
        'is_available'
    )

    search_fields = ('title', 'author', 'category')
    list_filter = ('category', 'condition', 'is_available')