from django.urls import path
from . import views

urlpatterns = [
    path('', views.exchange_list, name='exchange_list'),
    path('<int:exchange_id>/', views.exchange_detail, name='exchange_detail'),
    path('send/<int:book_id>/', views.send_request, name='send_request'),
    path('my-exchanges/', views.my_exchanges, name='my_exchanges'),
    path('<int:exchange_id>/respond/<str:action>/', views.respond_exchange, name='respond_exchange'),
    path('<int:exchange_id>/confirm/', views.confirm_exchange, name='confirm_exchange'),
]