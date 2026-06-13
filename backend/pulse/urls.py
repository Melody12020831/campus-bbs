from django.urls import path

from .views import CampusPulseView

urlpatterns = [
    path('', CampusPulseView.as_view(), name='campus-pulse'),
]
