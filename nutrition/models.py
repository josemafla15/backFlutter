from django.db import models
from django.conf import settings


class NutritionalGoal(models.Model):
    GOAL_CHOICES = [
        ('lose', 'Perder peso'),
        ('maintain', 'Mantener'),
        ('gain', 'Ganar masa'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='nutritional_goals')
    goal_type = models.CharField(max_length=20, choices=GOAL_CHOICES)
    calories = models.IntegerField()
    protein_g = models.IntegerField()
    carbs_g = models.IntegerField()
    fats_g = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.email} - {self.goal_type} - {self.created_at.date()}'


class FoodLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='food_logs')
    name = models.CharField(max_length=255)
    calories = models.FloatField()
    protein_g = models.FloatField()
    carbs_g = models.FloatField()
    fats_g = models.FloatField()
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f'{self.user.email} - {self.name} - {self.date}'


class FoodLogItem(models.Model):
    food_log = models.ForeignKey(FoodLog, on_delete=models.CASCADE, related_name='items')
    ingredient_name = models.CharField(max_length=255)
    quantity_g = models.FloatField()
    calories = models.FloatField()
    protein_g = models.FloatField()
    carbs_g = models.FloatField()
    fats_g = models.FloatField()

    def __str__(self):
        return f'{self.ingredient_name} - {self.quantity_g}g'
    
class GoalChangeLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='goal_change_logs'
    )
    calories = models.IntegerField()
    protein_g = models.IntegerField()
    carbs_g = models.IntegerField()
    fats_g = models.IntegerField()
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-changed_at']

    def __str__(self):
        return f'{self.user.email} - {self.calories} kcal - {self.changed_at.date()}'