from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import CadastroSerializer, LoginSerializer, UsuarioSerializer


class CadastroView(generics.CreateAPIView):
    """POST /api/cadastro/ (web) e /api/usuarios/cadastro/ (mobile)."""

    serializer_class = CadastroSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usuario = serializer.save()
        return Response(
            {"mensagem": "Cadastro realizado com sucesso!", "usuario": UsuarioSerializer(usuario).data},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """POST /api/login/ e /api/token/ — retorna {access, refresh, usuario}."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            return Response(
                {"detail": "Usuário ou senha inválidos."}, status=status.HTTP_401_UNAUTHORIZED
            )
        return Response(serializer.validated_data)


class MeuPerfilView(generics.RetrieveAPIView):
    """GET /api/me/ — dados do usuário autenticado."""

    serializer_class = UsuarioSerializer

    def get_object(self):
        return self.request.user
