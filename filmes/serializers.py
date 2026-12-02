from rest_framework import serializers

from .models import Favorito, Filme


class FilmeSerializer(serializers.ModelSerializer):
    imagem = serializers.SerializerMethodField()
    favorito_id = serializers.SerializerMethodField()

    class Meta:
        model = Filme
        fields = [
            "id", "titulo", "sinopse", "genero", "ano_lancamento",
            "duracao", "nota", "imagem", "favorito_id",
        ]

    def get_imagem(self, filme):
        """Caminhos relativos viram URL absoluta (necessário para o app no iPhone)."""
        request = self.context.get("request")
        if filme.imagem.startswith("/") and request is not None:
            return request.build_absolute_uri(filme.imagem)
        return filme.imagem

    def get_favorito_id(self, filme):
        """ID do favorito do usuário logado para este filme (ou None)."""
        mapa = self.context.get("favoritos_do_usuario", {})
        return mapa.get(filme.id)


class FavoritoSerializer(serializers.ModelSerializer):
    filme = FilmeSerializer(read_only=True)
    filme_id = serializers.PrimaryKeyRelatedField(
        queryset=Filme.objects.all(), source="filme", write_only=True
    )

    class Meta:
        model = Favorito
        fields = ["id", "filme", "filme_id", "data_favoritado"]
        read_only_fields = ["id", "data_favoritado"]

    def validate_filme_id(self, filme):
        usuario = self.context["request"].user
        if Favorito.objects.filter(usuario=usuario, filme=filme).exists():
            raise serializers.ValidationError("Este filme já está nos seus favoritos.")
        return filme

    def create(self, dados):
        # O usuário vem SEMPRE do token, nunca do corpo da requisição.
        return Favorito.objects.create(usuario=self.context["request"].user, **dados)
