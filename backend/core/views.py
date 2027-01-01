from django.contrib.auth import get_user_model
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.permissions import IsAuthenticated, AllowAny
from .serializers import RegisterSerializer

from django.conf import settings

User = get_user_model()

class GetSoftwareVersion(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"version": settings.APP_VERSION})
    
class CustomLoginView(ObtainAuthToken):

    permission_classes = [AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, _ = Token.objects.get_or_create(user=user)
        
        return Response({
            'token': token.key,
            'user_id': user.pk,
            'username': user.username,
            'email': user.email,
            'is_demo': user.username == 'demo_engineer'
        }, status=status.HTTP_200_OK)


class RegisterView(APIView):
    """
    Creates a new user and immediately issues an auth token 
    so the frontend can log them in without a second request.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)

        return Response({
            'token': token.key,
            'user_id': user.pk,
            'username': user.username,
            'email': user.email,
            'is_demo': False
        }, status=status.HTTP_201_CREATED)


class DemoLoginView(APIView):
    """
    1-click login for interviewers. Finds or creates a dedicated 
    demo user with an unusable password and returns a valid token.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        demo_user, created = User.objects.get_or_create(
            username='demo_engineer',
            defaults={'email': 'demo@telemetry.local'}
        )
        if created:
            demo_user.set_unusable_password()
            demo_user.save()

        token, _ = Token.objects.get_or_create(user=demo_user)

        return Response({
            'token': token.key,
            'user_id': demo_user.pk,
            'username': demo_user.username,
            'email': demo_user.email,
            'is_demo': True
        }, status=status.HTTP_200_OK)


class CustomLogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Avoid deleting the shared demo token if multiple interviewers test simultaneously
        if request.user.username != 'demo_engineer':
            request.user.auth_token.delete()
        return Response({"message": "Successfully logged out."}, status=status.HTTP_200_OK)
