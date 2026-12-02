from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase


class CadastroTests(APITestCase):
    def dados(self, **extra):
        base = {
            "nome": "Maria Silva",
            "email": "maria@exemplo.com",
            "password": "SenhaForte#123",
            "password2": "SenhaForte#123",
        }
        base.update(extra)
        return base

    def test_cadastro_web_cria_usuario(self):
        resposta = self.client.post("/api/cadastro/", self.dados(username="maria"), format="json")
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        usuario = User.objects.get(username="maria")
        self.assertTrue(usuario.check_password("SenhaForte#123"))
        self.assertNotEqual(usuario.password, "SenhaForte#123")  # senha com hash

    def test_cadastro_mobile_gera_username_pelo_email(self):
        resposta = self.client.post("/api/usuarios/cadastro/", self.dados(), format="json")
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data["usuario"]["username"], "maria")

    def test_senhas_diferentes_retorna_erro(self):
        resposta = self.client.post("/api/cadastro/", self.dados(password2="outra"), format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password2", resposta.data)

    def test_campos_obrigatorios(self):
        resposta = self.client.post("/api/cadastro/", {}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        for campo in ("nome", "email", "password", "password2"):
            self.assertIn(campo, resposta.data)

    def test_email_duplicado(self):
        self.client.post("/api/cadastro/", self.dados(), format="json")
        resposta = self.client.post("/api/cadastro/", self.dados(username="outra"), format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", resposta.data)


class LoginTests(APITestCase):
    def setUp(self):
        User.objects.create_user("joao", "joao@exemplo.com", "SenhaForte#123")

    def test_login_com_usuario(self):
        resposta = self.client.post("/api/login/", {"username": "joao", "password": "SenhaForte#123"})
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertIn("access", resposta.data)
        self.assertIn("refresh", resposta.data)

    def test_login_com_email(self):
        resposta = self.client.post("/api/login/", {"username": "JOAO@exemplo.com", "password": "SenhaForte#123"})
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

    def test_endpoint_token_mobile(self):
        resposta = self.client.post("/api/token/", {"username": "joao", "password": "SenhaForte#123"})
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertIn("access", resposta.data)

    def test_credenciais_invalidas(self):
        resposta = self.client.post("/api/login/", {"username": "joao", "password": "errada"})
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(resposta.data["detail"], "Usuário ou senha inválidos.")
