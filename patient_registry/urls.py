from django.urls import path,include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'observation', views.ObservationViewSet, basename='observation')

urlpatterns = [
    path('home/', views.Home, name='home'),
    path('api/fhir/', include(router.urls)),
]