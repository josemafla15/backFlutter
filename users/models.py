from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

class UserManager(BaseUserManager):
    def create_user(self, email, password=None):
        if not email:
            raise ValueError('El email es obligatorio')
        email = self.normalize_email(email)
        user = self.model(email=email)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password):
        user = self.create_user(email, password)
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.email


class UserProfile(models.Model):
    ACTIVITY_CHOICES = [
        ('sedentary', 'Sedentario'),
        ('moderate', 'Moderado'),
        ('active', 'Activo'),
    ]
    GOAL_CHOICES = [
        ('lose', 'Perder peso'),
        ('maintain', 'Mantener'),
        ('gain', 'Ganar masa'),
    ]
    GENDER_CHOICES = [
        ('male', 'Hombre'),
        ('female', 'Mujer'),
        ('other', 'Prefiero no decir'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, null=True, blank=True)
    weight_kg = models.FloatField(null=True, blank=True)
    height_cm = models.FloatField(null=True, blank=True)
    age = models.IntegerField(null=True, blank=True)
    activity_level = models.CharField(max_length=20, choices=ACTIVITY_CHOICES, null=True, blank=True)
    health_goal = models.CharField(max_length=20, choices=GOAL_CHOICES, null=True, blank=True)
    available_days = models.IntegerField(default=3)
    daily_calories = models.IntegerField(null=True, blank=True)
    daily_protein_g = models.IntegerField(null=True, blank=True)
    daily_carbs_g = models.IntegerField(null=True, blank=True)
    daily_fats_g = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Perfil de {self.user.email}'


class BodyWeightLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='weight_logs')
    weight_kg = models.FloatField()
    date = models.DateField()

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f'{self.user.email} - {self.weight_kg}kg - {self.date}'