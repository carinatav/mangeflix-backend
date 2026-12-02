"""Regras de negócio e importação do catálogo de filmes."""
import json
import re
import urllib.request
from pathlib import Path

from .models import Favorito, Filme

URL_FILMES_JSON = "https://raw.githubusercontent.com/danielvieira95/DESM-2/master/filmes.json"
ARQUIVO_SEED = Path(__file__).resolve().parent / "dados" / "filmes_seed.json"


def mapa_favoritos_do_usuario(usuario) -> dict[int, int]:
    """Retorna {filme_id: favorito_id} para o usuário autenticado."""
    if not usuario or not usuario.is_authenticated:
        return {}
    return dict(Favorito.objects.filter(usuario=usuario).values_list("filme_id", "id"))


def _numero(texto, padrao=0.0) -> float:
    achado = re.search(r"\d+(?:[.,]\d+)?", str(texto or ""))
    return float(achado.group().replace(",", ".")) if achado else padrao


def normalizar_item_json_professor(item: dict) -> dict:
    """Converte o formato do JSON de referência (nome, duração, ...) para o modelo Filme."""
    return {
        "titulo": item.get("nome", "").strip(),
        "imagem": item.get("imagem", ""),
        "duracao": item.get("duração", item.get("duracao", "")),
        "ano_lancamento": int(_numero(item.get("ano de lançamento", item.get("ano_lancamento")))),
        "nota": _numero(item.get("nota")),
    }


def salvar_filmes(itens: list[dict], modelo=Filme) -> int:
    """Cria ou atualiza filmes pelo título. Retorna quantos foram processados."""
    total = 0
    for dados in itens:
        titulo = dados.pop("titulo")
        if not titulo:
            continue
        existente = modelo.objects.filter(titulo=titulo).first()
        if existente:
            # não sobrescreve campos preenchidos com valores vazios
            for campo, valor in dados.items():
                if valor not in ("", None):
                    setattr(existente, campo, valor)
            existente.save()
        else:
            modelo.objects.create(titulo=titulo, **dados)
        total += 1
    return total


def carregar_seed(modelo=Filme) -> int:
    """Carrega o catálogo inicial (JSON do professor + sinopses/gêneros + filmes extras)."""
    itens = json.loads(ARQUIVO_SEED.read_text(encoding="utf-8"))
    return salvar_filmes([dict(i) for i in itens], modelo)


def importar_do_github(url: str = URL_FILMES_JSON) -> int:
    """Baixa o JSON de referência e importa/atualiza os filmes."""
    with urllib.request.urlopen(url, timeout=15) as resposta:
        itens = json.loads(resposta.read().decode("utf-8"))
    return salvar_filmes([normalizar_item_json_professor(i) for i in itens])
