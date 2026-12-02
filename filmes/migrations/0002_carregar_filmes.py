"""Migração de dados: popula o catálogo inicial automaticamente no `migrate`."""
from django.db import migrations


def carregar(apps, schema_editor):
    from filmes.services import carregar_seed

    carregar_seed(apps.get_model("filmes", "Filme"))


class Migration(migrations.Migration):
    dependencies = [("filmes", "0001_initial")]
    operations = [migrations.RunPython(carregar, migrations.RunPython.noop)]
