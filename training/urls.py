from django.urls import path
from .views import (
    RoutineListCreateView,
    RoutineDetailView,
    RoutineTemplatesView,
    ExerciseListView,
    WorkoutSessionStartView,
    WorkoutSessionLogSetView,
    WorkoutSessionFinishView,
    WorkoutSessionLastView,
    WorkoutSessionUpdateNotesView,
    PersonalRecordsView,
    WeeklyVolumeView,
)

urlpatterns = [
    path('routines/', RoutineListCreateView.as_view(), name='routines'),
    path('routines/templates/', RoutineTemplatesView.as_view(), name='routine-templates'),
    path('routines/<int:pk>/', RoutineDetailView.as_view(), name='routine-detail'),
    path('exercises/', ExerciseListView.as_view(), name='exercises'),

    # Sprint 6 — Sesión de entrenamiento
    path('sessions/start/', WorkoutSessionStartView.as_view(), name='session-start'),
    path('sessions/last/', WorkoutSessionLastView.as_view(), name='session-last'),
    path('sessions/<int:pk>/log-set/', WorkoutSessionLogSetView.as_view(), name='session-log-set'),
    path('sessions/<int:pk>/finish/', WorkoutSessionFinishView.as_view(), name='session-finish'),
    path('sessions/<int:pk>/notes/', WorkoutSessionUpdateNotesView.as_view(), name='session-notes'),

    # Sprint 7 — PRs y volumen semanal
    path('personal-records/', PersonalRecordsView.as_view(), name='personal-records'),
    path('weekly-volume/', WeeklyVolumeView.as_view(), name='weekly-volume'),
]