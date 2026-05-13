from django.urls import path
from .views import (
    FoodLogView, FoodLogDetailView,
    IngredientSearchView, FoodLogItemDetailView,
    GoalView, DailySummaryView,
    WeeklyCaloriesView, DailyMacrosView,  # Sprint 8
)

urlpatterns = [
    path('food-log/', FoodLogView.as_view(), name='food-log'),
    path('food-log/<int:pk>/', FoodLogDetailView.as_view(), name='food-log-detail'),
    path('food-log-item/<int:pk>/', FoodLogItemDetailView.as_view(), name='food-log-item-detail'),
    path('ingredient-search/', IngredientSearchView.as_view(), name='ingredient-search'),
    path('goal/', GoalView.as_view(), name='nutrition-goal'),
    path('daily-summary/', DailySummaryView.as_view(), name='daily-summary'),

    # Sprint 8 — Visualizaciones
    path('weekly-calories/', WeeklyCaloriesView.as_view(), name='weekly-calories'),
    path('daily-macros/', DailyMacrosView.as_view(), name='daily-macros'),
]