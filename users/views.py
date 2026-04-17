import random

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import UserConfirmationCode
from .serializers import AuthorizationValidator, ConfirmValidator, RegisterValidator


def generate_confirmation_code():
    return str(random.randint(100000, 999999))


class RegistrationAPIView(APIView):
    def post(self, request):
        serializer = RegisterValidator(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data.get('username')
        password = serializer.validated_data.get('password')

        user = User.objects.create_user(
            username=username,
            password=password,
            is_active=False,
        )
        code = generate_confirmation_code()
        UserConfirmationCode.objects.create(
            user=user,
            code=code,
        )

        return Response(status=status.HTTP_201_CREATED,
                        data={
                            'user_id': user.id,
                            'is_active': user.is_active,
                            'code': code,
                        })


class AuthorizationAPIView(APIView):
    def post(self, request):
        serializer = AuthorizationValidator(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data.get('username')
        password = serializer.validated_data.get('password')

        user = authenticate(username=username, password=password)
        if user is None:
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        if not user.is_active:
            return Response(status=status.HTTP_401_UNAUTHORIZED,
                            data={'error': 'User is not confirmed'})

        try:
            token = Token.objects.get(user=user)
        except Token.DoesNotExist:
            token = Token.objects.create(user=user)

        return Response(data={'key': token.key})


class ConfirmAPIView(APIView):
    def post(self, request):
        serializer = ConfirmValidator(data=request.data)
        serializer.is_valid(raise_exception=True)

        code = serializer.validated_data.get('code')
        try:
            user_code = UserConfirmationCode.objects.get(code=code)
        except UserConfirmationCode.DoesNotExist:
            return Response(status=status.HTTP_400_BAD_REQUEST,
                            data={'error': 'Invalid confirmation code'})

        user = user_code.user
        user.is_active = True
        user.save()
        user_code.delete()

        try:
            token = Token.objects.get(user=user)
        except Token.DoesNotExist:
            token = Token.objects.create(user=user)

        return Response(status=status.HTTP_200_OK,
                        data={'message': 'User confirmed',
                              'key': token.key})
