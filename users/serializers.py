from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.exceptions import ValidationError


class RegisterValidator(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField()

    def validate_username(self, username):
        try:
            User.objects.get(username=username)
        except User.DoesNotExist:
            return username
        raise ValidationError('Пользователь с таким именем уже существует')


class AuthorizationValidator(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField()


class ConfirmValidator(serializers.Serializer):
    code = serializers.RegexField(r'^\d{6}$')
