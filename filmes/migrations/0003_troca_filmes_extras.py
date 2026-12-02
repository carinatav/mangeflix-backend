"""Troca os 5 filmes extras pelos novos (Se Beber, Não Case! e romances no estilo Off Campus)."""
from django.db import migrations

FILMES_REMOVIDOS = ["Toy Story", "Interestelar", "O Rei Leão", "Matrix", "Divertida Mente"]


def trocar(apps, schema_editor):
    from filmes.services import carregar_seed

    Filme = apps.get_model("filmes", "Filme")
    Filme.objects.filter(titulo__in=FILMES_REMOVIDOS).delete()
    carregar_seed(Filme)


class Migration(migrations.Migration):
    dependencies = [("filmes", "0002_carregar_filmes")]
    operations = [migrations.RunPython(trocar, migrations.RunPython.noop)]
