from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model, authenticate

from training.routine_generator import generate_initial_routine
from nutrition.models import GoalChangeLog  # ← nuevo

from .models import UserProfile, BodyWeightLog
from .serializers import (
    RegisterSerializer, LoginSerializer,
    OnboardingSerializer, ProfileUpdateSerializer,
    BodyWeightLogSerializer
)
from datetime import date, timedelta


User = get_user_model()


def calculate_nutrition(weight, height, age, gender, activity, goal):
    # BMR según género
    if gender == 'male':
        bmr = 88.36 + (13.4 * weight) + (4.8 * height) - (5.7 * age)
    elif gender == 'female':
        bmr = 447.6 + (9.2 * weight) + (3.1 * height) - (4.3 * age)
    else:
        bmr_male = 88.36 + (13.4 * weight) + (4.8 * height) - (5.7 * age)
        bmr_female = 447.6 + (9.2 * weight) + (3.1 * height) - (4.3 * age)
        bmr = (bmr_male + bmr_female) / 2

    # Factor de actividad
    activity_factor = {
        'sedentary': 1.2,
        'moderate': 1.55,
        'active': 1.725,
    }.get(activity, 1.2)

    calories = bmr * activity_factor

    # Ajuste por objetivo
    if goal == 'lose':
        calories -= 300
    elif goal == 'gain':
        calories += 300

    calories = round(calories)

    # Macros
    protein_g = round((calories * 0.25) / 4)
    carbs_g = round((calories * 0.45) / 4)
    fats_g = round((calories * 0.30) / 9)

    return calories, protein_g, carbs_g, fats_g


class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = authenticate(
                email=serializer.validated_data['email'],
                password=serializer.validated_data['password']
            )
            if user:
                refresh = RefreshToken.for_user(user)
                return Response({
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                    'onboarding_completed': hasattr(user, 'profile'),
                })
            return Response(
                {'error': 'Credenciales inválidas'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OnboardingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if hasattr(request.user, 'profile'):
            return Response(
                {'error': 'El onboarding ya fue completado'},
                status=status.HTTP_400_BAD_REQUEST
            )
        serializer = OnboardingSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            available_days = int(request.data.get('available_days', 3))
            calories, protein_g, carbs_g, fats_g = calculate_nutrition(
                weight=data['weight_kg'],
                height=data['height_cm'],
                age=data['age'],
                gender=data.get('gender', 'other'),
                activity=data['activity_level'],
                goal=data['health_goal'],
            )
            UserProfile.objects.create(
                user=request.user,
                daily_calories=calories,
                daily_protein_g=protein_g,
                daily_carbs_g=carbs_g,
                daily_fats_g=fats_g,
                available_days=available_days,
                **data
            )
            generate_initial_routine(
                user=request.user,
                days=available_days,
                health_goal=data['health_goal'],
            )

            BodyWeightLog.objects.create(
                user=request.user,
                weight_kg=data['weight_kg'],
                date=date.today(),
            )

            # ← Registrar primer GoalChangeLog con valores calculados del onboarding
            GoalChangeLog.objects.create(
                user=request.user,
                calories=calories,
                protein_g=protein_g,
                carbs_g=carbs_g,
                fats_g=fats_g,
            )

            return Response({
                'message': 'Onboarding completado exitosamente',
                'daily_calories': calories,
                'daily_protein_g': protein_g,
                'daily_carbs_g': carbs_g,
                'daily_fats_g': fats_g,
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not hasattr(request.user, 'profile'):
            return Response(
                {'error': 'Perfil no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = OnboardingSerializer(request.user.profile)
        profile = request.user.profile
        return Response({
            **serializer.data,
            'daily_calories': profile.daily_calories,
            'daily_protein_g': profile.daily_protein_g,
            'daily_carbs_g': profile.daily_carbs_g,
            'daily_fats_g': profile.daily_fats_g,
        })

    def patch(self, request):
        if not hasattr(request.user, 'profile'):
            return Response(
                {'error': 'Perfil no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = ProfileUpdateSerializer(
            request.user.profile,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Perfil actualizado exitosamente',
                **serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BodyWeightLogView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Últimos 3 meses
        since = date.today() - timedelta(days=90)
        logs = BodyWeightLog.objects.filter(
            user=request.user,
            date__gte=since
        )
        serializer = BodyWeightLogSerializer(logs, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = BodyWeightLogSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)