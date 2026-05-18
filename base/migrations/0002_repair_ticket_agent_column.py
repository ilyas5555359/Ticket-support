from django.db import migrations


def add_agent_column_if_missing(apps, schema_editor):
    Ticket = apps.get_model('base', 'Ticket')
    table_name = Ticket._meta.db_table
    column_name = 'agent_id'

    with schema_editor.connection.cursor() as cursor:
        existing_columns = {
            column.name
            for column in schema_editor.connection.introspection.get_table_description(
                cursor,
                table_name,
            )
        }

    if column_name not in existing_columns:
        schema_editor.add_field(Ticket, Ticket._meta.get_field('agent'))


class Migration(migrations.Migration):
    atomic = False

    dependencies = [
        ('base', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(add_agent_column_if_missing, migrations.RunPython.noop),
    ]
