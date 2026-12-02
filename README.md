# 🎬 MangeFlix — Backend (Django REST Framework)

API REST do MangeFlix, usada tanto pelo **frontend web (Vue.js)** quanto pelo **app mobile (Flutter)**.

- Django 5 + Django REST Framework
- Autenticação **JWT** (SimpleJWT) sobre o modelo de usuário nativo do Django (senhas com hash)
- Banco **SQLite** via ORM do Django
- Variáveis sensíveis em `.env` (nunca versionado)
- Testes unitários + pipeline CI/CD no GitHub Actions

## ▶️ Como rodar (macOS)

```bash
./iniciar.sh
```

O script cria o ambiente virtual, instala as dependências, gera o `.env` com uma `SECRET_KEY` aleatória, aplica as migrações (que já **carregam 12 filmes**) e sobe o servidor em `0.0.0.0:8000` — mostrando o IP do Mac para usar no iPhone.

<details><summary>Passo a passo manual</summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # edite a DJANGO_SECRET_KEY
python manage.py migrate      # cria o banco e carrega os filmes
python manage.py createsuperuser   # opcional, para o /admin
python manage.py runserver 0.0.0.0:8000
```
</details>

Importar/atualizar os filmes do JSON de referência do professor:

```bash
python manage.py importar_filmes          # baixa do GitHub (cai no seed local se estiver offline)
python manage.py importar_filmes --local  # só o seed local
```

## 🧪 Testes

```bash
python manage.py test
```

## 🔌 Endpoints

| Método | Endpoint | Auth | Descrição |
|---|---|---|---|
| POST | `/api/cadastro/` | — | Cadastrar usuário (web) |
| POST | `/api/usuarios/cadastro/` | — | Cadastrar usuário (mobile) |
| POST | `/api/login/` | — | Login com usuário **ou e-mail** → `{access, refresh, usuario}` |
| POST | `/api/token/` | — | Mesmo login (rota pedida no app mobile) |
| POST | `/api/token/refresh/` | — | Renova o access token |
| GET | `/api/me/` | JWT | Dados do usuário logado |
| GET | `/api/filmes/` | — | Lista filmes (com `favorito_id` se logado) |
| GET | `/api/filmes/{id}/` | — | Detalhe do filme |
| GET | `/api/favoritos/` | JWT | Favoritos **do usuário logado** |
| POST | `/api/favoritos/` | JWT | `{"filme_id": 3}` — adiciona |
| DELETE | `/api/favoritos/{id}/` | JWT | Remove (só os próprios) |

Exemplo de cadastro:

```json
POST /api/cadastro/
{ "nome": "Maria", "username": "maria", "email": "maria@email.com",
  "password": "Senha#2026", "password2": "Senha#2026" }
```

Requisições autenticadas: `Authorization: Bearer <access>`.

### Regras de negócio
- O usuário do favorito vem **sempre do token**, nunca do corpo da requisição.
- `UniqueConstraint(usuario, filme)` impede favoritar o mesmo filme duas vezes (o serializer devolve 400 com mensagem amigável).
- O queryset de favoritos é filtrado pelo usuário — ninguém vê ou apaga favoritos de outra pessoa (404).

## 🗂️ Estrutura

```
config/            settings (lê o .env), urls raiz
usuarios/          serializers (cadastro/login), views, urls, tests
filmes/
  models.py        Filme, Favorito
  serializers.py   FilmeSerializer, FavoritoSerializer
  services.py      regras/importação do catálogo
  views.py         ViewSets
  urls.py          router DRF
  management/commands/importar_filmes.py
  migrations/0002_carregar_filmes.py   (carga inicial)
  dados/filmes_seed.json
  static/filmes/posters/               (pôsteres dos filmes extras)
  tests/
.github/workflows/ci.yml   testes em master/dev + build na master
```

## 🌿 Branches
- `master` → produção
- `dev` → desenvolvimento (merge em `master` via Pull Request)
