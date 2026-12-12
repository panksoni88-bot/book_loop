from django.contrib import admin
from .models import UserProfile


# Show user profiles in Django Admin Panel
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'address')