from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Sum, Max
from datetime import timedelta
from .models import Routine, RoutineExercise, Exercise, WorkoutSession, WorkoutSet, PersonalRecord


# ── Plantillas estáticas FIT-94 ────────────────────────────────────────────────
TEMPLATES = [
    {
        'id': 'full_body',
        'name': 'Full Body',
        'description': 'Trabaja todo el cuerpo en cada sesión. Ideal para principiantes o días limitados.',
        'exercises': [
            {'exercise_id': 13, 'name': 'Sentadilla',       'muscle_group': 'Piernas',  'sets': 4, 'reps': 10, 'order': 1},
            {'exercise_id': 1,  'name': 'Press de banca',   'muscle_group': 'Pecho',    'sets': 4, 'reps': 10, 'order': 2},
            {'exercise_id': 9,  'name': 'Remo con barra',   'muscle_group': 'Espalda',  'sets': 4, 'reps': 10, 'order': 3},
            {'exercise_id': 4,  'name': 'Press militar',    'muscle_group': 'Hombros',  'sets': 3, 'reps': 12, 'order': 4},
            {'exercise_id': 18, 'name': 'Plancha',          'muscle_group': 'Core',     'sets': 3, 'reps': 30, 'order': 5},
        ],
    },
    {
        'id': 'push_pull_legs',
        'name': 'Push / Pull / Legs',
        'description': 'Divide el entrenamiento en empuje, jalón y piernas. Ideal para 3-5 días.',
        'exercises': [
            {'exercise_id': 1,  'name': 'Press de banca',              'muscle_group': 'Pecho',    'sets': 4, 'reps': 10, 'order': 1},
            {'exercise_id': 2,  'name': 'Press inclinado con mancuernas','muscle_group': 'Pecho',  'sets': 3, 'reps': 12, 'order': 2},
            {'exercise_id': 4,  'name': 'Press militar',               'muscle_group': 'Hombros',  'sets': 4, 'reps': 10, 'order': 3},
            {'exercise_id': 5,  'name': 'Elevaciones laterales',       'muscle_group': 'Hombros',  'sets': 3, 'reps': 15, 'order': 4},
            {'exercise_id': 6,  'name': 'Extensiones de tríceps',      'muscle_group': 'Tríceps',  'sets': 3, 'reps': 12, 'order': 5},
            {'exercise_id': 8,  'name': 'Dominadas',                   'muscle_group': 'Espalda',  'sets': 4, 'reps': 8,  'order': 6},
            {'exercise_id': 9,  'name': 'Remo con barra',              'muscle_group': 'Espalda',  'sets': 4, 'reps': 10, 'order': 7},
            {'exercise_id': 11, 'name': 'Curl de bíceps con barra',    'muscle_group': 'Bíceps',   'sets': 3, 'reps': 12, 'order': 8},
            {'exercise_id': 13, 'name': 'Sentadilla',                  'muscle_group': 'Piernas',  'sets': 4, 'reps': 10, 'order': 9},
            {'exercise_id': 15, 'name': 'Peso muerto rumano',          'muscle_group': 'Piernas',  'sets': 3, 'reps': 12, 'order': 10},
            {'exercise_id': 20, 'name': 'Hip thrust',                  'muscle_group': 'Glúteos',  'sets': 3, 'reps': 15, 'order': 11},
        ],
    },
    {
        'id': 'upper_lower',
        'name': 'Upper / Lower',
        'description': 'Alterna entre tren superior e inferior. Ideal para 4 días a la semana.',
        'exercises': [
            {'exercise_id': 1,  'name': 'Press de banca',           'muscle_group': 'Pecho',   'sets': 4, 'reps': 10, 'order': 1},
            {'exercise_id': 8,  'name': 'Dominadas',                'muscle_group': 'Espalda', 'sets': 4, 'reps': 8,  'order': 2},
            {'exercise_id': 4,  'name': 'Press militar',            'muscle_group': 'Hombros', 'sets': 3, 'reps': 12, 'order': 3},
            {'exercise_id': 9,  'name': 'Remo con barra',           'muscle_group': 'Espalda', 'sets': 3, 'reps': 10, 'order': 4},
            {'exercise_id': 11, 'name': 'Curl de bíceps con barra', 'muscle_group': 'Bíceps',  'sets': 3, 'reps': 12, 'order': 5},
            {'exercise_id': 6,  'name': 'Extensiones de tríceps',   'muscle_group': 'Tríceps', 'sets': 3, 'reps': 12, 'order': 6},
            {'exercise_id': 13, 'name': 'Sentadilla',               'muscle_group': 'Piernas', 'sets': 4, 'reps': 10, 'order': 7},
            {'exercise_id': 17, 'name': 'Peso muerto',              'muscle_group': 'Espalda', 'sets': 4, 'reps': 8,  'order': 8},
            {'exercise_id': 14, 'name': 'Prensa de piernas',        'muscle_group': 'Piernas', 'sets': 3, 'reps': 12, 'order': 9},
            {'exercise_id': 20, 'name': 'Hip thrust',               'muscle_group': 'Glúteos', 'sets': 3, 'reps': 15, 'order': 10},
            {'exercise_id': 19, 'name': 'Abdominales',              'muscle_group': 'Core',    'sets': 3, 'reps': 20, 'order': 11},
        ],
    },
]


class ExerciseListView(APIView):
    """GET /api/training/exercises/?q=<query>&muscle=<grupo> — FIT-91"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        exercises = Exercise.objects.all()
        q = request.query_params.get('q', '').strip()
        muscle = request.query_params.get('muscle', '').strip()

        if q:
            exercises = exercises.filter(name__icontains=q)
        if muscle:
            exercises = exercises.filter(muscle_group__icontains=muscle)

        data = [
            {
                'id': e.id,
                'name': e.name,
                'muscle_group': e.muscle_group,
                'description': e.description,
            }
            for e in exercises
        ]
        return Response(data)


class RoutineListCreateView(APIView):
    """
    GET  /api/training/routines/  — listar rutinas del usuario
    POST /api/training/routines/  — crear rutina con ejercicios FIT-91/92/93
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        routines = Routine.objects.filter(
            user=request.user
        ).prefetch_related('exercises__exercise')
        data = []
        for routine in routines:
            exercises = []
            for re in routine.exercises.all():
                exercises.append({
                    'id': re.id,
                    'exercise_id': re.exercise.id,
                    'name': re.exercise.name,
                    'muscle_group': re.exercise.muscle_group,
                    'sets': re.sets,
                    'reps': re.reps,
                    'order': re.order,
                })
            data.append({
                'id': routine.id,
                'name': routine.name,
                'exercises': exercises,
            })
        return Response(data)

    def post(self, request):
        name = request.data.get('name', '').strip()
        exercises_data = request.data.get('exercises', [])

        if not name:
            return Response(
                {'error': 'El nombre de la rutina es obligatorio.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if not exercises_data:
            return Response(
                {'error': 'La rutina debe tener al menos un ejercicio.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        for item in exercises_data:
            if not Exercise.objects.filter(pk=item.get('exercise_id')).exists():
                return Response(
                    {'error': f"Ejercicio {item.get('exercise_id')} no encontrado."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        routine = Routine.objects.create(
            user=request.user,
            name=name,
            is_template=False,
        )

        for item in exercises_data:
            RoutineExercise.objects.create(
                routine=routine,
                exercise=Exercise.objects.get(pk=item['exercise_id']),
                sets=int(item.get('sets', 3)),
                reps=int(item.get('reps', 10)),
                order=int(item.get('order', 1)),
            )

        return Response(
            _serialize_routine(routine),
            status=status.HTTP_201_CREATED
        )


class RoutineDetailView(APIView):
    """
    PUT    /api/training/routines/<id>/  — editar rutina FIT-96
    DELETE /api/training/routines/<id>/  — eliminar rutina FIT-97
    """
    permission_classes = [IsAuthenticated]

    def _get_routine(self, pk, user):
        try:
            return Routine.objects.get(pk=pk, user=user)
        except Routine.DoesNotExist:
            return None

    def put(self, request, pk):
        routine = self._get_routine(pk, request.user)
        if not routine:
            return Response(
                {'error': 'Rutina no encontrada.'},
                status=status.HTTP_404_NOT_FOUND
            )

        name = request.data.get('name', '').strip()
        exercises_data = request.data.get('exercises', [])

        if not name:
            return Response(
                {'error': 'El nombre de la rutina es obligatorio.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if not exercises_data:
            return Response(
                {'error': 'La rutina debe tener al menos un ejercicio.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        routine.name = name
        routine.save()

        routine.exercises.all().delete()
        for item in exercises_data:
            try:
                exercise = Exercise.objects.get(pk=item['exercise_id'])
            except Exercise.DoesNotExist:
                return Response(
                    {'error': f"Ejercicio {item.get('exercise_id')} no encontrado."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            RoutineExercise.objects.create(
                routine=routine,
                exercise=exercise,
                sets=int(item.get('sets', 3)),
                reps=int(item.get('reps', 10)),
                order=int(item.get('order', 1)),
            )

        return Response(_serialize_routine(routine))

    def delete(self, request, pk):
        routine = self._get_routine(pk, request.user)
        if not routine:
            return Response(
                {'error': 'Rutina no encontrada.'},
                status=status.HTTP_404_NOT_FOUND
            )
        routine.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class RoutineTemplatesView(APIView):
    """GET /api/training/routines/templates/ — FIT-94/95"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(TEMPLATES)


# ── Sprint 6 — Sesión de entrenamiento ────────────────────────────────────────

class WorkoutSessionStartView(APIView):
    """
    POST /api/training/sessions/start/  — FIT-34/100/101
    Body: { "routine_id": <int> }
    Retorna: { id, routine_id, routine_name, exercises, started_at }
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        routine_id = request.data.get('routine_id')
        if not routine_id:
            return Response(
                {'error': 'routine_id es obligatorio.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            routine = Routine.objects.get(pk=routine_id, user=request.user)
        except Routine.DoesNotExist:
            return Response(
                {'error': 'Rutina no encontrada.'},
                status=status.HTTP_404_NOT_FOUND
            )

        session = WorkoutSession.objects.create(
            user=request.user,
            routine=routine,
        )

        # Construir lista de ejercicios con peso sugerido (último set registrado o 0)
        exercises = []
        for re in routine.exercises.all():
            # Buscar el último peso usado para este ejercicio por este usuario
            last_set = WorkoutSet.objects.filter(
                session__user=request.user,
                exercise=re.exercise,
            ).order_by('-id').first()

            exercises.append({
                'exercise_id': re.exercise.id,
                'name': re.exercise.name,
                'muscle_group': re.exercise.muscle_group,
                'sets': re.sets,
                'reps': re.reps,
                'order': re.order,
                'suggested_weight': last_set.weight_kg if last_set else 0.0,
            })

        return Response({
            'id': session.id,
            'routine_id': routine.id,
            'routine_name': routine.name,
            'exercises': exercises,
            'started_at': session.started_at.isoformat(),
        }, status=status.HTTP_201_CREATED)


class WorkoutSessionLogSetView(APIView):
    """
    POST /api/training/sessions/<id>/log-set/  — FIT-35/102/103/104
    Body: { "exercise_id": <int>, "set_number": <int>, "reps": <int>, "weight_kg": <float> }
    Retorna: { set_id, is_pr, previous_pr }
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            session = WorkoutSession.objects.get(pk=pk, user=request.user)
        except WorkoutSession.DoesNotExist:
            return Response(
                {'error': 'Sesión no encontrada.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if session.finished_at is not None:
            return Response(
                {'error': 'La sesión ya fue finalizada.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        exercise_id = request.data.get('exercise_id')
        set_number = request.data.get('set_number')
        reps = request.data.get('reps')
        weight_kg = request.data.get('weight_kg')

        if any(v is None for v in [exercise_id, set_number, reps, weight_kg]):
            return Response(
                {'error': 'exercise_id, set_number, reps y weight_kg son obligatorios.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            exercise = Exercise.objects.get(pk=exercise_id)
        except Exercise.DoesNotExist:
            return Response(
                {'error': 'Ejercicio no encontrado.'},
                status=status.HTTP_404_NOT_FOUND
            )

        workout_set = WorkoutSet.objects.create(
            session=session,
            exercise=exercise,
            set_number=int(set_number),
            reps=int(reps),
            weight_kg=float(weight_kg),
        )

        # Detectar PR automáticamente
        previous_pr = PersonalRecord.objects.filter(
            user=request.user,
            exercise=exercise,
        ).order_by('-weight_kg').first()

        is_pr = False
        previous_pr_weight = previous_pr.weight_kg if previous_pr else None

        if float(weight_kg) > 0:
            if previous_pr is None or float(weight_kg) > previous_pr.weight_kg:
                PersonalRecord.objects.create(
                    user=request.user,
                    exercise=exercise,
                    weight_kg=float(weight_kg),
                )
                is_pr = True

        return Response({
            'set_id': workout_set.id,
            'is_pr': is_pr,
            'previous_pr': previous_pr_weight,
        }, status=status.HTTP_201_CREATED)


class WorkoutSessionFinishView(APIView):
    """
    POST /api/training/sessions/<id>/finish/  — FIT-36/105/106
    Body: { "notes": "<texto libre>" }
    Retorna resumen completo: volumen, duración, PRs, series por ejercicio
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            session = WorkoutSession.objects.get(pk=pk, user=request.user)
        except WorkoutSession.DoesNotExist:
            return Response(
                {'error': 'Sesión no encontrada.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if session.finished_at is not None:
            return Response(
                {'error': 'La sesión ya fue finalizada.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        notes = request.data.get('notes', '')
        session.finished_at = timezone.now()
        session.notes = notes
        session.save()

        # Calcular duración en segundos
        duration_seconds = int((session.finished_at - session.started_at).total_seconds())

        # Series planificadas por ejercicio (desde la rutina)
        planned_sets_by_exercise = {}
        total_planned_sets = 0
        if session.routine:
            for re in session.routine.exercises.all():
                planned_sets_by_exercise[re.exercise.id] = re.sets
                total_planned_sets += re.sets

        # Agrupar sets por ejercicio y calcular volumen
        all_sets = WorkoutSet.objects.filter(session=session).select_related('exercise')
        total_volume = 0.0
        exercises_summary = {}

        for ws in all_sets:
            ex_id = ws.exercise.id
            ex_name = ws.exercise.name
            volume = ws.reps * ws.weight_kg
            total_volume += volume

            if ex_id not in exercises_summary:
                exercises_summary[ex_id] = {
                    'exercise_id': ex_id,
                    'name': ex_name,
                    'sets_completed': 0,
                    'sets_planned': planned_sets_by_exercise.get(ex_id, 0),
                    'total_reps': 0,
                    'max_weight': 0.0,
                    'volume': 0.0,
                }
            exercises_summary[ex_id]['sets_completed'] += 1
            exercises_summary[ex_id]['total_reps'] += ws.reps
            exercises_summary[ex_id]['volume'] += volume
            if ws.weight_kg > exercises_summary[ex_id]['max_weight']:
                exercises_summary[ex_id]['max_weight'] = ws.weight_kg

        # PRs logrados en esta sesión
        # Son los PersonalRecord creados durante esta sesión (comparando con fecha de hoy)
        prs_today = PersonalRecord.objects.filter(
            user=request.user,
            date=session.finished_at.date(),
        ).select_related('exercise')

        prs = [
            {
                'exercise_id': pr.exercise.id,
                'exercise_name': pr.exercise.name,
                'weight_kg': pr.weight_kg,
            }
            for pr in prs_today
        ]

        return Response({
            'session_id': session.id,
            'routine_name': session.routine.name if session.routine else '',
            'started_at': session.started_at.isoformat(),
            'finished_at': session.finished_at.isoformat(),
            'duration_seconds': duration_seconds,
            'total_volume': round(total_volume, 1),
            'total_sets': all_sets.count(),
            'total_planned_sets': total_planned_sets,
            'exercises': list(exercises_summary.values()),
            'personal_records': prs,
            'notes': notes,
        })


class WorkoutSessionLastView(APIView):
    """
    GET /api/training/sessions/last/  — FIT-25/98/99
    Retorna la última sesión completada con su rutina y ejercicios.
    Si no hay sesiones, retorna 204.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        last_session = WorkoutSession.objects.filter(
            user=request.user,
            finished_at__isnull=False,
        ).select_related('routine').order_by('-finished_at').first()

        if not last_session or not last_session.routine:
            return Response(status=status.HTTP_204_NO_CONTENT)

        routine = last_session.routine
        exercises = []
        for re in routine.exercises.all():
            last_set = WorkoutSet.objects.filter(
                session__user=request.user,
                exercise=re.exercise,
            ).order_by('-id').first()

            exercises.append({
                'exercise_id': re.exercise.id,
                'name': re.exercise.name,
                'muscle_group': re.exercise.muscle_group,
                'sets': re.sets,
                'reps': re.reps,
                'order': re.order,
                'suggested_weight': last_set.weight_kg if last_set else 0.0,
            })

        return Response({
            'routine_id': routine.id,
            'routine_name': routine.name,
            'last_session_date': last_session.finished_at.date().isoformat(),
            'exercises': exercises,
        })


class WorkoutSessionUpdateNotesView(APIView):
    """
    PATCH /api/training/sessions/<id>/notes/  — FIT-106
    Body: { "notes": "<texto libre>" }
    Permite actualizar la nota de una sesión ya finalizada.
    """
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        try:
            session = WorkoutSession.objects.get(pk=pk, user=request.user)
        except WorkoutSession.DoesNotExist:
            return Response(
                {'error': 'Sesión no encontrada.'},
                status=status.HTTP_404_NOT_FOUND
            )

        notes = request.data.get('notes', '')
        session.notes = notes
        session.save()
        return Response({'notes': notes})




# ── Sprint 7 — PRs y volumen semanal ──────────────────────────────────────────

class PersonalRecordsView(APIView):
    """
    GET /api/training/personal-records/  — FIT-27/109/110
    Retorna el PR más reciente (mayor peso) por ejercicio con su fecha.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Para cada ejercicio con PR, obtener el de mayor peso
        # Usamos una subconsulta: agrupar por ejercicio y tomar el de max weight
        exercise_ids = PersonalRecord.objects.filter(
            user=request.user
        ).values_list('exercise_id', flat=True).distinct()

        prs = []
        for ex_id in exercise_ids:
            pr = PersonalRecord.objects.filter(
                user=request.user,
                exercise_id=ex_id,
            ).order_by('-weight_kg', '-date').first()

            prs.append({
                'exercise_id': pr.exercise.id,
                'exercise_name': pr.exercise.name,
                'muscle_group': pr.exercise.muscle_group,
                'weight_kg': pr.weight_kg,
                'date': pr.date.isoformat(),
            })

        # Ordenar por grupo muscular, luego por nombre
        prs.sort(key=lambda x: (x['muscle_group'], x['exercise_name']))
        return Response(prs)


class WeeklyVolumeView(APIView):
    """
    GET /api/training/weekly-volume/  — FIT-28/113/114
    Retorna el volumen total (sum reps*weight) por semana para las últimas 8 semanas.
    Incluye porcentaje de cambio respecto a la semana anterior.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        today = timezone.now().date()
        # Inicio de la semana actual (lunes)
        week_start = today - timedelta(days=today.weekday())

        weeks = []
        for i in range(7, -1, -1):  # 8 semanas, de más antigua a más reciente
            start = week_start - timedelta(weeks=i)
            end = start + timedelta(days=6)

            sets = WorkoutSet.objects.filter(
                session__user=request.user,
                session__finished_at__date__gte=start,
                session__finished_at__date__lte=end,
                session__finished_at__isnull=False,
            )

            volume = sum(ws.reps * ws.weight_kg for ws in sets)

            weeks.append({
                'week_start': start.isoformat(),
                'week_end': end.isoformat(),
                'volume': round(volume, 1),
                'label': f'{start.day}/{start.month}',
            })

        # Calcular porcentaje de cambio semana actual vs anterior
        current_volume = weeks[-1]['volume']
        previous_volume = weeks[-2]['volume']

        if previous_volume > 0:
            pct_change = round(((current_volume - previous_volume) / previous_volume) * 100, 1)
        elif current_volume > 0:
            pct_change = 100.0
        else:
            pct_change = 0.0

        return Response({
            'weeks': weeks,
            'current_volume': current_volume,
            'previous_volume': previous_volume,
            'pct_change': pct_change,
        })

# ── Helper ─────────────────────────────────────────────────────────────────────
def _serialize_routine(routine):
    routine.refresh_from_db()
    exercises = []
    for re in routine.exercises.all():
        exercises.append({
            'id': re.id,
            'exercise_id': re.exercise.id,
            'name': re.exercise.name,
            'muscle_group': re.exercise.muscle_group,
            'sets': re.sets,
            'reps': re.reps,
            'order': re.order,
        })
    return {
        'id': routine.id,
        'name': routine.name,
        'exercises': exercises,
    }