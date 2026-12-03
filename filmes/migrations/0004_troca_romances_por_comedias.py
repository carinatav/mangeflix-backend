"""Troca os filmes de romance por comédias."""
from django.db import migrations

FILMES_REMOVIDOS = ["Para Todos os Garotos que Já Amei", "After", "Minha Culpa", "Todos Menos Você"]


def trocar(apps, schema_editor):
    from filmes.services import carregar_seed

    Filme = apps.get_model("filmes", "Filme")
    Filme.objects.filter(titulo__in=FILMES_REMOVIDOS).delete()
    carregar_seed(Filme)


class Migration(migrations.Migration):
    dependencies = [("filmes", "0003_troca_filmes_extras")]
    operations = [migrations.RunPython(trocar, migrations.RunPython.noop)]
