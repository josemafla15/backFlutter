from rest_framework import serializers
from .models import FoodLog, FoodLogItem, GoalChangeLog   

class FoodLogItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodLogItem
        fields = ['id', 'ingredient_name', 'quantity_g', 'calories', 'protein_g', 'carbs_g', 'fats_g']
        read_only_fields = ['id']


class FoodLogSerializer(serializers.ModelSerializer):
    items = FoodLogItemSerializer(many=True, read_only=True)

    class Meta:
        model = FoodLog
        fields = ['id', 'name', 'calories', 'protein_g', 'carbs_g', 'fats_g', 'date', 'items']
        read_only_fields = ['id']


class FoodLogCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    date = serializers.DateField()
    items = FoodLogItemSerializer(many=True)

    def validate_items(self, value):
        if len(value) == 0:
            raise serializers.ValidationError('Debe incluir al menos un ingrediente.')
        return value

    def create(self, validated_data):
        items_data = validated_data.pop('items')

        # Calcular totales sumando los ingredientes
        total_calories = sum(i['calories'] for i in items_data)
        total_protein = sum(i['protein_g'] for i in items_data)
        total_carbs = sum(i['carbs_g'] for i in items_data)
        total_fats = sum(i['fats_g'] for i in items_data)

        food_log = FoodLog.objects.create(
            calories=round(total_calories, 2),
            protein_g=round(total_protein, 2),
            carbs_g=round(total_carbs, 2),
            fats_g=round(total_fats, 2),
            **validated_data
        )

        for item in items_data:
            FoodLogItem.objects.create(food_log=food_log, **item)

        return food_log
    
class GoalChangeLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = GoalChangeLog
        fields = ['id', 'calories', 'protein_g', 'carbs_g', 'fats_g', 'changed_at']
        read_only_fields = ['id', 'changed_at']
 
 
class GoalUpdateSerializer(serializers.Serializer):
    calories = serializers.IntegerField(min_value=1)
    protein_g = serializers.IntegerField(min_value=1)
    carbs_g = serializers.IntegerField(min_value=1)
    fats_g = serializers.IntegerField(min_value=1)
 