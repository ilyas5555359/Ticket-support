import copy

from django.db import migrations


def add_missing_columns(model, field_names, schema_editor, defaults=None):
    defaults = defaults or {}
    table_name = model._meta.db_table
    with schema_editor.connection.cursor() as cursor:
        existing_columns = {
            column.name
            for column in schema_editor.connection.introspection.get_table_description(
                cursor,
                table_name,
            )
        }

    for field_name in field_names:
        field = model._meta.get_field(field_name)
        if field.column not in existing_columns:
            field = copy.copy(field)
            if field_name in defaults:
                field.default = defaults[field_name]
            schema_editor.add_field(model, field)


def repair_remaining_base_schema(apps, schema_editor):
    Profil = apps.get_model('base', 'Profil')
    HistoriqueAction = apps.get_model('base', 'HistoriqueAction')
    ModeleReponse = apps.get_model('base', 'ModeleReponse')
    Satisfaction = apps.get_model('base', 'Satisfaction')

    with schema_editor.connection.cursor() as cursor:
        existing_tables = set(schema_editor.connection.introspection.table_names(cursor))

    add_missing_columns(
        Profil,
        ['role'],
        schema_editor,
        defaults={'role': 'CLIENT'},
    )

    for model in [ModeleReponse, HistoriqueAction, Satisfaction]:
        if model._meta.db_table not in existing_tables:
            schema_editor.create_model(model)


class Migration(migrations.Migration):
    atomic = False

    dependencies = [
        ('base', '0003_repair_ticket_missing_columns'),
    ]

    operations = [
        migrations.RunPython(repair_remaining_base_schema, migrations.RunPython.noop),
    ]
