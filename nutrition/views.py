from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from datetime import date, timedelta
from .models import FoodLog
import requests as req
import os


from .models import FoodLog, FoodLogItem, GoalChangeLog
from .serializers import (
    FoodLogSerializer, FoodLogCreateSerializer,
    GoalChangeLogSerializer, GoalUpdateSerializer,
)


FOOD_TRANSLATIONS = {
    'arroz': 'rice', 'pollo': 'chicken', 'carne': 'beef',
    'cerdo': 'pork', 'pescado': 'fish', 'atun': 'tuna',
    'atún': 'tuna', 'huevo': 'egg', 'huevos': 'eggs',
    'leche': 'milk', 'queso': 'cheese', 'papa': 'potato',
    'papas': 'potato', 'yuca': 'cassava', 'platano': 'plantain',
    'plátano': 'plantain', 'banano': 'banana', 'manzana': 'apple',
    'naranja': 'orange', 'zanahoria': 'carrot', 'lechuga': 'lettuce',
    'tomate': 'tomato', 'cebolla': 'onion', 'aguacate': 'avocado',
    'frijol': 'beans', 'frijoles': 'beans', 'lenteja': 'lentils',
    'lentejas': 'lentils', 'pasta': 'pasta', 'pan': 'bread',
    'avena': 'oats', 'aceite': 'oil', 'mantequilla': 'butter',
    'azucar': 'sugar', 'azúcar': 'sugar', 'res': 'beef',
    'salmon': 'salmon', 'salmón': 'salmon', 'maiz': 'corn',
    'maíz': 'corn', 'espinaca': 'spinach', 'espinacas': 'spinach',
    'brocoli': 'broccoli', 'brócoli': 'broccoli', 'pimiento': 'pepper',
    'ajo': 'garlic', 'yogur': 'yogurt', 'almendra': 'almond',
    'almendras': 'almond', 'nuez': 'walnut', 'nueces': 'walnut',
    'cereza': 'cherry', 'uva': 'grape', 'uvas': 'grape',
    'fresa': 'strawberry', 'fresas': 'strawberry', 'piña': 'pineapple',
    'mango': 'mango', 'papaya': 'papaya', 'pera': 'pear',
    'limon': 'lemon', 'limón': 'lemon', 'apio': 'celery',
    'pepino': 'cucumber', 'remolacha': 'beet', 'coliflor': 'cauliflower',
    'habichuela': 'green beans', 'arveja': 'peas', 'arvejas': 'peas',
    'garbanzo': 'chickpeas', 'garbanzos': 'chickpeas', 'trigo': 'wheat',
    'harina': 'flour', 'crema': 'cream', 'jamon': 'ham',
    'jamón': 'ham', 'salchicha': 'sausage', 'tocino': 'bacon',
    'pavo': 'turkey', 'cordero': 'lamb', 'camaron': 'shrimp',
    'camarón': 'shrimp', 'camarones': 'shrimp',
}


class FoodLogView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        date_str = request.query_params.get('date', str(date.today()))
        logs = FoodLog.objects.filter(
            user=request.user,
            date=date_str
        ).prefetch_related('items')
        serializer = FoodLogSerializer(logs, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = FoodLogCreateSerializer(data=request.data)
        if serializer.is_valid():
            food_log = serializer.save(user=request.user)
            return Response(
                FoodLogSerializer(food_log).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FoodLogDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        try:
            log = FoodLog.objects.get(pk=pk, user=request.user)
            log.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except FoodLog.DoesNotExist:
            return Response(
                {'error': 'Registro no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )


class IngredientSearchView(APIView):
    permission_classes = [IsAuthenticated]

    EXCLUDE_KEYWORDS = [
        'restaurant', 'pan dulce', 'fast food', 'mcdonald',
        'burger king', 'pizza', 'cookie', 'snack',
    ]

    def get(self, request):
        query = request.query_params.get('q', '').strip().lower()
        if not query:
            return Response(
                {'error': 'Parámetro q requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )

        translated = FOOD_TRANSLATIONS.get(query, query)
        search_query = f"{translated} raw"

        api_key = os.getenv('USDA_API_KEY')

        try:
            response = req.get(
                'https://api.nal.usda.gov/fdc/v1/foods/search',
                params={
                    'query': search_query,
                    'api_key': api_key,
                    'pageSize': 20,
                    'dataType': 'SR Legacy',
                },
                timeout=30,
            )

            data = response.json()
            foods = data.get('foods', [])

            if not foods:
                return Response(
                    {'error': f'No se encontró "{query}"'},
                    status=status.HTTP_404_NOT_FOUND
                )

            filtered = [
                f for f in foods
                if not any(
                    kw in f.get('description', '').lower()
                    for kw in self.EXCLUDE_KEYWORDS
                )
            ]

            if not filtered:
                filtered = foods

            filtered = filtered[:5]

            results = []
            for food in filtered:
                nutrients = {
                    n['nutrientName']: n['value']
                    for n in food.get('foodNutrients', [])
                }
                calories = float(nutrients.get('Energy', 0))

                if calories > 900:
                    continue

                results.append({
                    'name': food.get('description', query),
                    'calories_per_100g': calories,
                    'protein_per_100g': float(nutrients.get('Protein', 0)),
                    'carbs_per_100g': float(nutrients.get('Carbohydrate, by difference', 0)),
                    'fats_per_100g': float(nutrients.get('Total lipid (fat)', 0)),
                })

            return Response(results)

        except Exception as e:
            print(f"ERROR ingredient search: {type(e).__name__}: {e}")
            return Response(
                {'error': f'Error: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class FoodLogItemDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        try:
            item = FoodLogItem.objects.get(pk=pk, food_log__user=request.user)
            food_log = item.food_log

            item.delete()

            remaining = food_log.items.all()
            food_log.calories = round(sum(i.calories for i in remaining), 2)
            food_log.protein_g = round(sum(i.protein_g for i in remaining), 2)
            food_log.carbs_g = round(sum(i.carbs_g for i in remaining), 2)
            food_log.fats_g = round(sum(i.fats_g for i in remaining), 2)
            food_log.save()

            return Response(
                FoodLogSerializer(food_log).data,
                status=status.HTTP_200_OK
            )
        except FoodLogItem.DoesNotExist:
            return Response(
                {'error': 'Ingrediente no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )


class GoalView(APIView):
    """
    GET  /api/nutrition/goal/        → objetivo actual + historial de cambios
    POST /api/nutrition/goal/        → actualiza UserProfile + crea GoalChangeLog
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = getattr(request.user, 'profile', None)
        if not profile:
            return Response(
                {'error': 'Perfil no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )

        logs = GoalChangeLog.objects.filter(user=request.user)
        return Response({
            'current': {
                'calories': profile.daily_calories,
                'protein_g': profile.daily_protein_g,
                'carbs_g': profile.daily_carbs_g,
                'fats_g': profile.daily_fats_g,
            },
            'history': GoalChangeLogSerializer(logs, many=True).data,
        })

    def post(self, request):
        profile = getattr(request.user, 'profile', None)
        if not profile:
            return Response(
                {'error': 'Perfil no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = GoalUpdateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data

        profile.daily_calories = data['calories']
        profile.daily_protein_g = data['protein_g']
        profile.daily_carbs_g = data['carbs_g']
        profile.daily_fats_g = data['fats_g']
        profile.save()

        log = GoalChangeLog.objects.create(
            user=request.user,
            calories=data['calories'],
            protein_g=data['protein_g'],
            carbs_g=data['carbs_g'],
            fats_g=data['fats_g'],
        )

        return Response({
            'message': 'Objetivo actualizado correctamente',
            'current': {
                'calories': profile.daily_calories,
                'protein_g': profile.daily_protein_g,
                'carbs_g': profile.daily_carbs_g,
                'fats_g': profile.daily_fats_g,
            },
            'log': GoalChangeLogSerializer(log).data,
        }, status=status.HTTP_200_OK)


class DailySummaryView(APIView):
    """
    GET /api/nutrition/daily-summary/?date=YYYY-MM-DD
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = getattr(request.user, 'profile', None)
        if not profile:
            return Response(
                {'error': 'Perfil no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )

        date_str = request.query_params.get('date', str(date.today()))

        logs = FoodLog.objects.filter(user=request.user, date=date_str)

        consumed_calories = sum(l.calories for l in logs)
        consumed_protein = sum(l.protein_g for l in logs)
        consumed_carbs = sum(l.carbs_g for l in logs)
        consumed_fats = sum(l.fats_g for l in logs)

        goal_calories = profile.daily_calories or 0
        goal_protein = profile.daily_protein_g or 0
        goal_carbs = profile.daily_carbs_g or 0
        goal_fats = profile.daily_fats_g or 0

        def pct(consumed, goal):
            if goal == 0:
                return 0.0
            return round((consumed / goal) * 100, 1)

        return Response({
            'date': date_str,
            'consumed': {
                'calories': round(consumed_calories, 1),
                'protein_g': round(consumed_protein, 1),
                'carbs_g': round(consumed_carbs, 1),
                'fats_g': round(consumed_fats, 1),
            },
            'goal': {
                'calories': goal_calories,
                'protein_g': goal_protein,
                'carbs_g': goal_carbs,
                'fats_g': goal_fats,
            },
            'percentages': {
                'calories': pct(consumed_calories, goal_calories),
                'protein_g': pct(consumed_protein, goal_protein),
                'carbs_g': pct(consumed_carbs, goal_carbs),
                'fats_g': pct(consumed_fats, goal_fats),
            },
        })


# ── Sprint 8 — Visualizaciones ────────────────────────────────────────────────

class WeeklyCaloriesView(APIView):
    """
    GET /api/nutrition/weekly-calories/   — FIT-38 (115/116/117/118)
    Calorías consumidas por día los últimos 7 días + objetivo diario.
    Días sin registro retornan calories=0.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = getattr(request.user, 'profile', None)
        if not profile:
            return Response(
                {'error': 'Perfil no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )

        goal_calories = profile.daily_calories or 0
        today = date.today()

        days = []
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            logs = FoodLog.objects.filter(user=request.user, date=day)
            consumed = round(sum(l.calories for l in logs), 1)
            if goal_calories > 0 and consumed > 0:
                pct = consumed / goal_calories
                if pct > 1.0:
                    bar_status = 'over'
                elif pct >= 0.85:
                    bar_status = 'good'
                else:
                    bar_status = 'low'
            else:
                bar_status = 'empty'

            days.append({
                'date': day.isoformat(),
                'label': _day_label(day),
                'calories': consumed,
                'over_goal': consumed > goal_calories if goal_calories > 0 else False,
                'bar_status': bar_status,
            })

        return Response({
            'goal_calories': goal_calories,
            'days': days,
        })


class DailyMacrosView(APIView):
    """
    GET /api/nutrition/daily-macros/?date=YYYY-MM-DD   — FIT-39/40 (119/120/121/122/123/124)
    Macros del día + calorías quemadas en entrenamiento + balance neto.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from training.models import WorkoutSet

        profile = getattr(request.user, 'profile', None)
        if not profile:
            return Response(
                {'error': 'Perfil no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )

        date_str = request.query_params.get('date', str(date.today()))

        logs = FoodLog.objects.filter(user=request.user, date=date_str)
        consumed_calories = round(sum(l.calories for l in logs), 1)
        consumed_protein = round(sum(l.protein_g for l in logs), 1)
        consumed_carbs = round(sum(l.carbs_g for l in logs), 1)
        consumed_fats = round(sum(l.fats_g for l in logs), 1)

        # FIT-122/123: calorías quemadas desde sesiones del día (0 si no hay sesión)
        day_sets = WorkoutSet.objects.filter(
            session__user=request.user,
            session__finished_at__date=date_str,
            session__finished_at__isnull=False,
        )
        burned_calories = round(
            sum(ws.reps * ws.weight_kg * 0.05 for ws in day_sets), 1
        )

        # FIT-121: balance neto
        net_balance = round(consumed_calories - burned_calories, 1)

        total_macros_g = consumed_protein + consumed_carbs + consumed_fats

        def pct(val):
            if total_macros_g == 0:
                return 0.0
            return round((val / total_macros_g) * 100, 1)

        return Response({
            'date': date_str,
            'macros': {
                'protein_g': consumed_protein,
                'carbs_g': consumed_carbs,
                'fats_g': consumed_fats,
                'protein_pct': pct(consumed_protein),
                'carbs_pct': pct(consumed_carbs),
                'fats_pct': pct(consumed_fats),
            },
            'calories': {
                'consumed': consumed_calories,
                'burned': burned_calories,
                'net': net_balance,
                'goal': profile.daily_calories or 0,
            },
        })


def _day_label(d):
    labels = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']
    return labels[d.weekday()]