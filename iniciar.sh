#!/usr/bin/env bash
# Prepara e sobe o backend MangeFlix (macOS/Linux).
set -e
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  echo "▶ Criando ambiente virtual..."
  python3 -m venv .venv
fi
source .venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt

[ -f .env ] || { cp .env.example .env; SECRET=$(python -c "import secrets;print(secrets.token_urlsafe(50))"); sed -i.bak "s|troque-por-uma-chave-grande-e-aleatoria|$SECRET|" .env && rm -f .env.bak; echo "▶ .env criado"; }

python manage.py migrate

IP=$(ipconfig getifaddr en0 2>/dev/null || hostname -I 2>/dev/null | awk '{print $1}')
echo ""
echo "✅ API no ar:"
echo "   Web (Vue):        http://localhost:8000/api/"
echo "   iPhone (Flutter): http://${IP:-SEU_IP}:8000/api/   (mesma rede Wi-Fi)"
echo "   Admin:            http://localhost:8000/admin/  (crie com: python manage.py createsuperuser)"
echo ""
python manage.py runserver 0.0.0.0:8000
