import os
import anthropic
from datetime import date

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from nutrition.models import FoodLog
from training.models import WorkoutSet


def _build_user_context(user) -> str:
    profile = getattr(user, 'profile', None)
    today = str(date.today())

    if profile:
        goal_map = {
            'lose_weight': 'pérdida de peso',
            'maintain':    'mantenimiento',
            'gain_muscle': 'ganancia muscular / volumen',
        }
        health_goal  = goal_map.get(profile.health_goal, profile.health_goal or 'no definido')
        goal_cal     = profile.daily_calories  or 0
        goal_protein = profile.daily_protein_g or 0
        goal_carbs   = profile.daily_carbs_g   or 0
        goal_fats    = profile.daily_fats_g    or 0
        weight_kg    = profile.weight_kg       or 'no registrado'
        height_cm    = profile.height_cm       or 'no registrado'
        age          = profile.age             or 'no registrado'
        gender_map   = {'M': 'masculino', 'F': 'femenino', 'O': 'otro'}
        gender       = gender_map.get(profile.gender, 'no registrado')
        activity     = profile.activity_level  or 'no definido'
    else:
        health_goal  = 'no definido'
        goal_cal = goal_protein = goal_carbs = goal_fats = 0
        weight_kg = 'no registrado'
        activity  = 'no definido'

    logs = FoodLog.objects.filter(user=user, date=today)
    consumed_cal     = round(sum(l.calories  for l in logs), 1)
    consumed_protein = round(sum(l.protein_g for l in logs), 1)
    consumed_carbs   = round(sum(l.carbs_g   for l in logs), 1)
    consumed_fats    = round(sum(l.fats_g    for l in logs), 1)

    remaining_cal     = round(goal_cal     - consumed_cal,     1)
    remaining_protein = round(goal_protein - consumed_protein, 1)
    remaining_carbs   = round(goal_carbs   - consumed_carbs,   1)
    remaining_fats    = round(goal_fats    - consumed_fats,    1)

    day_sets = WorkoutSet.objects.filter(
        session__user=user,
        session__finished_at__date=today,
        session__finished_at__isnull=False,
    )
    burned_cal = round(sum(ws.reps * ws.weight_kg * 0.05 for ws in day_sets), 1)

    context = f"""
=== DATOS REALES DEL USUARIO HOY ({today}) ===

PERFIL:
- Objetivo: {health_goal}
- Peso actual: {weight_kg} kg
- Estatura: {height_cm} cm
- Edad: {age} años
- Género: {gender}
- Nivel de actividad: {activity}

OBJETIVOS DIARIOS:
- Calorías:  {goal_cal} kcal
- Proteína:  {goal_protein} g
- Carbohidratos: {goal_carbs} g
- Grasas:    {goal_fats} g

CONSUMIDO HOY:
- Calorías:  {consumed_cal} kcal  (faltan {remaining_cal} kcal)
- Proteína:  {consumed_protein} g  (faltan {remaining_protein} g)
- Carbohidratos: {consumed_carbs} g  (faltan {remaining_carbs} g)
- Grasas:    {consumed_fats} g  (faltan {remaining_fats} g)

ENTRENAMIENTO HOY:
- Calorías quemadas estimadas: {burned_cal} kcal
- Balance neto: {round(consumed_cal - burned_cal, 1)} kcal

=== FIN DE DATOS DEL USUARIO ===
"""
    return context.strip()


SYSTEM_PROMPT_TEMPLATE = """
Eres un asistente de fitness y nutrición dentro de la app NutriFit.
Respondes en español, de forma clara, directa y motivadora.

IMPORTANTE:
- Puedes usar los datos reales del usuario para responder preguntas personalizadas.
- No generes planes de alimentación ni rutinas de entrenamiento completas.
- Aclara siempre que no reemplazas a un nutricionista ni a un entrenador personal.
- Si la pregunta no tiene relación con fitness, nutrición o salud, indica amablemente que estás especializado en esos temas.
- Respuestas concisas: máximo 3-4 párrafos cortos.

{user_context}
"""


class ChatMessageView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        message = request.data.get('message', '').strip()
        history = request.data.get('history', [])

        if not message:
            return Response(
                {'error': 'El campo message es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not isinstance(history, list):
            history = []

        valid_roles = {'user', 'assistant'}
        history = [
            h for h in history
            if isinstance(h, dict)
            and h.get('role') in valid_roles
            and isinstance(h.get('content'), str)
        ]

        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            return Response(
                {'error': 'Servicio de chat no configurado'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        try:
            user_context = _build_user_context(request.user)
            system_prompt = SYSTEM_PROMPT_TEMPLATE.format(user_context=user_context)

            client = anthropic.Anthropic(api_key=api_key)

            messages = history + [{"role": "user", "content": message}]

            response = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=1024,
                system=system_prompt,
                messages=messages,
            )

            reply = response.content[0].text

            return Response({'reply': reply}, status=status.HTTP_200_OK)

        except anthropic.AuthenticationError:
            return Response(
                {'error': 'Error de autenticación con el servicio de chat'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except anthropic.RateLimitError:
            return Response(
                {'error': 'Demasiadas solicitudes. Intenta en un momento'},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )
        except Exception as e:
            print(f"ERROR ChatMessageView: {type(e).__name__}: {e}")
            return Response(
                {'error': 'Error interno del servicio de chat'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )