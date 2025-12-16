from django.urls import path
from .views import PayRentView, ResolveDepositView

urlpatterns = [
    path('pay-rent/', PayRentView.as_view()),
    path('resolve-deposit/<int:deposit_id>/', ResolveDepositView.as_view()),
]
