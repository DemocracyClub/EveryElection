from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("organisations", "0086_organisationboundaryreview_review_body"),
    ]

    operations = [
        migrations.RunPython(
            migrations.RunPython.noop, migrations.RunPython.noop
        ),
    ]
