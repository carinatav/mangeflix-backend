from rest_framework import mixins, permissions, viewsets

from .models import Favorito, Filme
from .serializers import FavoritoSerializer, FilmeSerializer
from .services import mapa_favoritos_do_usuario


class FilmeViewSet(viewsets.ReadOnlyModelViewSet):
    """GET /api/filmes/ e GET /api/filmes/{id}/ — catálogo público (somente leitura)."""

    queryset = Filme.objects.all()
    serializer_class = FilmeSerializer
    permission_classes = [permissions.AllowAny]

    def get_serializer_context(self):
        contexto = super().get_serializer_context()
        contexto["favoritos_do_usuario"] = mapa_favoritos_do_usuario(self.request.user)
        return contexto


class FavoritoViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """GET/POST /api/favoritos/ e DELETE /api/favoritos/{id}/ — exige JWT."""

    serializer_class = FavoritoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Cada usuário só enxerga (e só pode apagar) os próprios favoritos.
        return Favorito.objects.filter(usuario=self.request.user).select_related("filme")

    def get_serializer_context(self):
        contexto = super().get_serializer_context()
        contexto["favoritos_do_usuario"] = mapa_favoritos_do_usuario(self.request.user)
        return contexto
