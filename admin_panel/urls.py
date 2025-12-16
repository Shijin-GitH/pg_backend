from django.urls import path
from .views import AdminDashboardView
from .views import AdminTenantListView
from .views import AdminPaymentTrackingView
from .views import AdminCheckoutTenantView
from .views import AdminAddTenantView
from .views import MakeUserAdminView

urlpatterns = [
    path('dashboard/', AdminDashboardView.as_view()),
    path('tenants/', AdminTenantListView.as_view()),
    path('payments/', AdminPaymentTrackingView.as_view()),
    path('checkout/<int:booking_id>/', AdminCheckoutTenantView.as_view()),
    path('add-tenant/', AdminAddTenantView.as_view()),
    path('make-admin/', MakeUserAdminView.as_view()),

]
