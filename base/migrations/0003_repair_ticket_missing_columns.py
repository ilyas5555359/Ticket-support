import copy

from django.db import migrations


def add_missing_ticket_columns(apps, schema_editor):
    Ticket = apps.get_model('base', 'Ticket')
    table_name = Ticket._meta.db_table
    fallback_defaults = {
        'categorie': 'General',
    }

    with schema_editor.connection.cursor() as cursor:
        existing_columns = {
            column.name
            for column in schema_editor.connection.introspection.get_table_description(
                cursor,
                table_name,
            )
        }

    for field_name in [
        'categorie',
        'fichier_joint',
        'temps_resolution_estime',
        'date_resolution',
    ]:
        field = Ticket._meta.get_field(field_name)
        if field.column not in existing_columns:
            field = copy.copy(field)
            if field_name in fallback_defaults:
                field.default = fallback_defaults[field_name]
            schema_editor.add_field(Ticket, field)


class Migration(migrations.Migration):
    atomic = False

    dependencies = [
        ('base', '0002_repair_ticket_agent_column'),
    ]

    operations = [
        migrations.RunPython(add_missing_ticket_columns, migrations.RunPython.noop),
    ]
