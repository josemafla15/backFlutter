from .models import Exercise, Routine, RoutineExercise


def generate_initial_routine(user, days, health_goal):
    """
    Genera una rutina inicial según los días disponibles y el objetivo.
    """
    if days <= 2:
        _create_full_body(user, days)
    elif days == 3:
        if health_goal == 'gain':
            _create_push_pull_legs(user)
        else:
            _create_full_body(user, days)
    elif days == 4:
        _create_upper_lower(user)
    else:
        _create_push_pull_legs(user)


def _create_full_body(user, days):
    routine = Routine.objects.create(
        user=user,
        name='Full Body',
        is_template=False,
    )
    exercises = [
        (13, 4, 10),  # Sentadilla
        (1,  4, 10),  # Press de banca
        (9,  4, 10),  # Remo con barra
        (4,  3, 12),  # Press militar
        (18, 3, 30),  # Plancha (reps = segundos)
    ]
    for order, (exercise_id, sets, reps) in enumerate(exercises, start=1):
        RoutineExercise.objects.create(
            routine=routine,
            exercise=Exercise.objects.get(pk=exercise_id),
            sets=sets,
            reps=reps,
            order=order,
        )


def _create_push_pull_legs(user):
    routines = [
        ('Push — Pecho, Hombros y Tríceps', [
            (1,  4, 10),  # Press de banca
            (2,  3, 12),  # Press inclinado
            (4,  4, 10),  # Press militar
            (5,  3, 15),  # Elevaciones laterales
            (6,  3, 12),  # Extensiones tríceps
        ]),
        ('Pull — Espalda y Bíceps', [
            (8,  4, 8),   # Dominadas
            (9,  4, 10),  # Remo con barra
            (10, 3, 12),  # Jalón al pecho
            (11, 3, 12),  # Curl bíceps
            (12, 3, 12),  # Curl martillo
        ]),
        ('Legs — Piernas y Glúteos', [
            (13, 4, 10),  # Sentadilla
            (14, 4, 12),  # Prensa
            (15, 3, 12),  # Peso muerto rumano
            (20, 3, 15),  # Hip thrust
            (18, 3, 30),  # Plancha
        ]),
    ]
    for name, exercises in routines:
        routine = Routine.objects.create(user=user, name=name, is_template=False)
        for order, (exercise_id, sets, reps) in enumerate(exercises, start=1):
            RoutineExercise.objects.create(
                routine=routine,
                exercise=Exercise.objects.get(pk=exercise_id),
                sets=sets,
                reps=reps,
                order=order,
            )


def _create_upper_lower(user):
    routines = [
        ('Upper — Tren Superior', [
            (1,  4, 10),  # Press de banca
            (8,  4, 8),   # Dominadas
            (4,  3, 12),  # Press militar
            (9,  3, 10),  # Remo con barra
            (11, 3, 12),  # Curl bíceps
            (6,  3, 12),  # Extensiones tríceps
        ]),
        ('Lower — Tren Inferior', [
            (13, 4, 10),  # Sentadilla
            (17, 4, 8),   # Peso muerto
            (14, 3, 12),  # Prensa
            (20, 3, 15),  # Hip thrust
            (19, 3, 20),  # Abdominales
        ]),
    ]
    for name, exercises in routines:
        routine = Routine.objects.create(user=user, name=name, is_template=False)
        for order, (exercise_id, sets, reps) in enumerate(exercises, start=1):
            RoutineExercise.objects.create(
                routine=routine,
                exercise=Exercise.objects.get(pk=exercise_id),
                sets=sets,
                reps=reps,
                order=order,
            )