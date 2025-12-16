from django.urls import path
from .views import CreateComplaintView, ResolveComplaintView

urlpatterns = [
    path('create/', CreateComplaintView.as_view()),
    path('resolve/<int:complaint_id>/', ResolveComplaintView.as_view()),
]
