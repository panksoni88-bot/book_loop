from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

admin.site.site_header = "BookLoop Admin"
admin.site.site_title = "BookLoop Admin"
admin.site.index_title = "Store & Community Management"

urlpatterns = [
    # Admin panel
    path('admin/', admin.site.urls),

    # Home, About and Contact pages
    path('', include('core.urls')),

    # User login, register and profile
    path('accounts/', include('accounts.urls')),

    # Book listing and details
    path('books/', include('books.urls')),

    # Buying and orders
    path('orders/', include('orders.urls')),

    # Book exchange
    path('exchanges/', include('exchanges.urls')),

    # Buyer and seller chat
    path('messaging/', include('messaging.urls')),
]

# Show uploaded book images during development
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )