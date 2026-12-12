
from django.urls import path
from . import views

urlpatterns = [
    path('', views.book_list, name='book_list'),
    path('<int:book_id>/', views.book_detail, name='book_detail'),
    path('<int:book_id>/review/', views.add_review, name='add_review'),
    path('review/<int:review_id>/edit/', views.edit_review, name='edit_review'),
    path('review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    path('add/', views.add_book, name='add_book'),
    path('<int:book_id>/edit/', views.edit_book, name='edit_book'),
    path('my-books/', views.my_books, name='my_books'),
    path('wishlist/', views.my_wishlist, name='my_wishlist'),
    path('<int:book_id>/wishlist/', views.toggle_wishlist, name='toggle_wishlist'),

    # ML Smart Search
    path('smart-search/', views.smart_book_search, name='smart_book_search'),
]
