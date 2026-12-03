from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.reverse import reverse


@api_view(["GET"])
@permission_classes([AllowAny])
def api_root(request, format=None):
    """Raiz pública da API MangeFlix: lista as rotas disponíveis."""

    def url(nome):
        return reverse(nome, request=request, format=format)

    return Response(
        {
            "filmes": url("filme-list"),
            "favoritos (JWT)": url("favorito-list"),
            "cadastro": url("cadastro"),
            "login / token": url("token"),
            "token refresh": url("token-refresh"),
            "meu perfil (JWT)": url("me"),
        }
    )
