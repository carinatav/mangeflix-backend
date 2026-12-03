from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from filmes.models import Favorito, Filme
from filmes.services import normalizar_item_json_professor


class FilmesApiTests(APITestCase):
    def test_filmes_novos_no_catalogo(self):
        titulos = set(Filme.objects.values_list("titulo", flat=True))
        self.assertIn("Se Beber, Não Case!", titulos)
        self.assertIn("As Branquelas", titulos)
        self.assertNotIn("After", titulos)
        self.assertNotIn("Matrix", titulos)

    def test_catalogo_tem_pelo_menos_10_filmes(self):
        resposta = self.client.get("/api/filmes/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(resposta.data), 10)
        primeiro = resposta.data[0]
        for campo in ("titulo", "sinopse", "genero", "ano_lancamento", "duracao", "nota", "imagem"):
            self.assertIn(campo, primeiro)

    def test_imagem_relativa_vira_url_absoluta(self):
        filme = Filme.objects.create(
            titulo="Filme Local", ano_lancamento=2024, imagem="/static/filmes/posters/local.png"
        )
        resposta = self.client.get(f"/api/filmes/{filme.id}/")
        self.assertTrue(resposta.data["imagem"].startswith("http://testserver/static/"))

    def test_detalhe_filme(self):
        filme = Filme.objects.first()
        resposta = self.client.get(f"/api/filmes/{filme.id}/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["titulo"], filme.titulo)

    def test_normaliza_json_do_professor(self):
        item = {"nome": "X", "imagem": "http://a/b.jpg", "duração": "2,8 horas",
                "ano de lançamento": "2026", "nota": "5"}
        dados = normalizar_item_json_professor(item)
        self.assertEqual(dados["ano_lancamento"], 2026)
        self.assertEqual(dados["nota"], 5.0)
        self.assertEqual(dados["duracao"], "2,8 horas")


class FavoritosApiTests(APITestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana", "ana@x.com", "SenhaForte#123")
        self.bia = User.objects.create_user("bia", "bia@x.com", "SenhaForte#123")
        self.filme = Filme.objects.first()

    def logar(self, usuario):
        resposta = self.client.post("/api/login/", {"username": usuario.username, "password": "SenhaForte#123"})
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {resposta.data['access']}")

    def test_favoritos_exige_autenticacao(self):
        self.assertEqual(self.client.get("/api/favoritos/").status_code, status.HTTP_401_UNAUTHORIZED)
        resposta = self.client.post("/api/favoritos/", {"filme_id": self.filme.id})
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_adicionar_e_listar_favorito(self):
        self.logar(self.ana)
        resposta = self.client.post("/api/favoritos/", {"filme_id": self.filme.id}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        lista = self.client.get("/api/favoritos/")
        self.assertEqual(len(lista.data), 1)
        self.assertEqual(lista.data[0]["filme"]["id"], self.filme.id)

    def test_nao_permite_favorito_duplicado(self):
        self.logar(self.ana)
        self.client.post("/api/favoritos/", {"filme_id": self.filme.id}, format="json")
        resposta = self.client.post("/api/favoritos/", {"filme_id": self.filme.id}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Favorito.objects.filter(usuario=self.ana).count(), 1)

    def test_usuario_ignorado_no_corpo_da_requisicao(self):
        self.logar(self.ana)
        self.client.post("/api/favoritos/", {"filme_id": self.filme.id, "usuario": self.bia.id}, format="json")
        self.assertTrue(Favorito.objects.filter(usuario=self.ana).exists())
        self.assertFalse(Favorito.objects.filter(usuario=self.bia).exists())

    def test_cada_usuario_ve_apenas_os_seus(self):
        Favorito.objects.create(usuario=self.bia, filme=self.filme)
        self.logar(self.ana)
        self.assertEqual(len(self.client.get("/api/favoritos/").data), 0)

    def test_nao_remove_favorito_de_outro_usuario(self):
        favorito_bia = Favorito.objects.create(usuario=self.bia, filme=self.filme)
        self.logar(self.ana)
        resposta = self.client.delete(f"/api/favoritos/{favorito_bia.id}/")
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(Favorito.objects.filter(id=favorito_bia.id).exists())

    def test_remover_favorito(self):
        self.logar(self.ana)
        criado = self.client.post("/api/favoritos/", {"filme_id": self.filme.id}, format="json")
        resposta = self.client.delete(f"/api/favoritos/{criado.data['id']}/")
        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Favorito.objects.filter(usuario=self.ana).exists())

    def test_catalogo_indica_favorito_do_usuario(self):
        self.logar(self.ana)
        criado = self.client.post("/api/favoritos/", {"filme_id": self.filme.id}, format="json")
        detalhe = self.client.get(f"/api/filmes/{self.filme.id}/")
        self.assertEqual(detalhe.data["favorito_id"], criado.data["id"])
