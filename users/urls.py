from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import RegisterView, LoginView, OnboardingView, ProfileView, BodyWeightLogView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('onboarding/', OnboardingView.as_view(), name='onboarding'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('weight-log/', BodyWeightLogView.as_view(), name='weight-log'),  # ← nuevo

]