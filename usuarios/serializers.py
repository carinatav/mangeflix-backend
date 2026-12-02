from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken


class UsuarioSerializer(serializers.ModelSerializer):
    nome = serializers.CharField(source="first_name", read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "nome", "email"]


class CadastroSerializer(serializers.ModelSerializer):
    nome = serializers.CharField(source="first_name", max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    password2 = serializers.CharField(write_only=True, label="Confirmação de senha")

    class Meta:
        model = User
        fields = ["id", "username", "nome", "email", "password", "password2"]
        extra_kwargs = {"username": {"required": False}}

    def validate_email(self, email):
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("Já existe uma conta com este e-mail.")
        return email.lower()

    def validate(self, dados):
        if dados["password"] != dados["password2"]:
            raise serializers.ValidationError({"password2": "As senhas não conferem."})
        # Se não vier username, usa a parte antes do @ do e-mail.
        if not dados.get("username"):
            base = dados["email"].split("@")[0]
            username, n = base, 1
            while User.objects.filter(username__iexact=username).exists():
                n += 1
                username = f"{base}{n}"
            dados["username"] = username
        elif User.objects.filter(username__iexact=dados["username"]).exists():
            raise serializers.ValidationError({"username": "Este nome de usuário já está em uso."})
        usuario_temp = User(username=dados["username"], email=dados["email"], first_name=dados["first_name"])
        validate_password(dados["password"], usuario_temp)
        return dados

    def create(self, dados):
        dados.pop("password2")
        return User.objects.create_user(
            username=dados["username"],
            email=dados["email"],
            first_name=dados["first_name"],
            password=dados["password"],
        )


class LoginSerializer(serializers.Serializer):
    """Aceita usuário OU e-mail + senha e devolve os tokens JWT."""

    username = serializers.CharField(label="Usuário ou e-mail")
    password = serializers.CharField(write_only=True)

    def validate(self, dados):
        identificador = dados["username"].strip()
        if "@" in identificador:
            encontrado = User.objects.filter(email__iexact=identificador).first()
            identificador = encontrado.username if encontrado else identificador
        usuario = authenticate(
            request=self.context.get("request"), username=identificador, password=dados["password"]
        )
        if usuario is None:
            raise serializers.ValidationError(
                {"detail": "Usuário ou senha inválidos."}, code="authorization"
            )
        refresh = RefreshToken.for_user(usuario)
        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "usuario": UsuarioSerializer(usuario).data,
        }
