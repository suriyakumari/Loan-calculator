from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('', RedirectView.as_view(pattern_name='dashboard', permanent=False)),
    path('transactions/chart-data/', views.transactions_chart_data, name='transactions_chart_data'),
]
