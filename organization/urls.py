# organization/urls.py
from django.urls import path
from .views import BusinessListCreateView, BusinessDetailView, BusinessMembershipView, BusinessSettingsView

urlpatterns = [
    path('businesses/', BusinessListCreateView.as_view(), name='business-list-create'),
    path('businesses/<int:pk>/', BusinessDetailView.as_view(), name='business-detail'),
    path('businesses/<int:business_id>/members/', BusinessMembershipView.as_view(), name='business-members'),
    path('businesses/<int:pk>/settings/', BusinessSettingsView.as_view(), name='business-settings'),
]
