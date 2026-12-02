from django.core.management.base import BaseCommand

from filmes.services import URL_FILMES_JSON, carregar_seed, importar_do_github


class Command(BaseCommand):
    help = "Importa os filmes do JSON de referência (GitHub). Use --local para usar o seed do projeto."

    def add_arguments(self, parser):
        parser.add_argument("--url", default=URL_FILMES_JSON)
        parser.add_argument("--local", action="store_true", help="Carrega apenas o arquivo seed local")

    def handle(self, *args, **opcoes):
        if opcoes["local"]:
            total = carregar_seed()
            self.stdout.write(self.style.SUCCESS(f"{total} filmes carregados do seed local."))
            return
        try:
            total = importar_do_github(opcoes["url"])
            self.stdout.write(self.style.SUCCESS(f"{total} filmes importados de {opcoes['url']}"))
        except Exception as erro:  # sem internet, por exemplo
            self.stderr.write(f"Falha ao baixar ({erro}). Usando seed local.")
            total = carregar_seed()
            self.stdout.write(self.style.SUCCESS(f"{total} filmes carregados do seed local."))
