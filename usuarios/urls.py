from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import CadastroView, LoginView, MeuPerfilView

urlpatterns = [
    path("cadastro/", CadastroView.as_view(), name="cadastro"),
    path("usuarios/cadastro/", CadastroView.as_view(), name="usuarios-cadastro"),
    path("login/", LoginView.as_view(), name="login"),
    path("token/", LoginView.as_view(), name="token"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("me/", MeuPerfilView.as_view(), name="me"),
]
