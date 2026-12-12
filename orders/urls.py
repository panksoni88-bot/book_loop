from django.urls import path
from . import views

urlpatterns = [
    path('checkout/<int:book_id>/', views.checkout, name='checkout'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('order/<int:order_id>/update-status/', views.update_status, name='update_order_status'),
]