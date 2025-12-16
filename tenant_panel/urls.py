from django.urls import path
from .views import (
    TenantDashboardView,
    TenantPaymentHistoryView,
    TenantComplaintListView,
    TenantBookingView
)

urlpatterns = [
    path('dashboard/', TenantDashboardView.as_view()),
    path('payments/', TenantPaymentHistoryView.as_view()),
    path('complaints/', TenantComplaintListView.as_view()),
    path('booking/', TenantBookingView.as_view()),
]
