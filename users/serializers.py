from rest_framework import serializers
from django.contrib.auth import get_user_model

from .models import UserProfile, BodyWeightLog


User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['email', 'password']

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class OnboardingSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            'gender',
            'weight_kg',
            'height_cm',
            'age',
            'activity_level',
            'health_goal',
            'available_days',
        ]

    def validate_weight_kg(self, value):
        if value < 30 or value > 250:
            raise serializers.ValidationError('El peso debe estar entre 30 y 250 kg.')
        return value

    def validate_height_cm(self, value):
        if value < 130 or value > 220:
            raise serializers.ValidationError('La altura debe estar entre 130 y 220 cm.')
        return value

    def validate_age(self, value):
        if value < 13 or value > 80:
            raise serializers.ValidationError('La edad debe estar entre 13 y 80 años.')
        return value
    

class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['weight_kg', 'height_cm', 'age']

    def validate_weight_kg(self, value):
        if value < 30 or value > 250:
            raise serializers.ValidationError('El peso debe estar entre 30 y 250 kg.')
        return value

    def validate_height_cm(self, value):
        if value < 130 or value > 220:
            raise serializers.ValidationError('La altura debe estar entre 130 y 220 cm.')
        return value

    def validate_age(self, value):
        if value < 13 or value > 80:
            raise serializers.ValidationError('La edad debe estar entre 13 y 80 años.')
        return value
    
class BodyWeightLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = BodyWeightLog
        fields = ['id', 'weight_kg', 'date']
        read_only_fields = ['id']

    def validate_weight_kg(self, value):
        if value < 30 or value > 250:
            raise serializers.ValidationError('El peso debe estar entre 30 y 250 kg.')
        return value