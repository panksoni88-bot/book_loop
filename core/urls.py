from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    # Sustainability dashboard
    path('sustainability/', views.sustainability_dashboard, name='sustainability'),

    # Admin dashboard (staff only)
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # Notifications
    path('notifications/', views.notifications_list, name='notifications'),
    path('notifications/<int:notification_id>/open/', views.open_notification, name='open_notification'),
    path('notifications/mark-all/', views.mark_all_read, name='mark_all_read'),
]