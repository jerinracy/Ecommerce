from django.db import migrations


def ensure_default_site(apps, schema_editor):
    Site = apps.get_model("sites", "Site")
    SocialApp = apps.get_model("socialaccount", "SocialApp")

    site, _ = Site.objects.update_or_create(
        id=1,
        defaults={
            "domain": "127.0.0.1:8000",
            "name": "127.0.0.1:8000",
        },
    )

    for social_app in SocialApp.objects.all():
        social_app.sites.add(site)


class Migration(migrations.Migration):

    dependencies = [
        ("customers", "0004_address_created_at_address_delivery_instructions_and_more"),
        ("sites", "0002_alter_domain_unique"),
        ("socialaccount", "0006_alter_socialaccount_extra_data"),
    ]

    operations = [
        migrations.RunPython(ensure_default_site, migrations.RunPython.noop),
    ]
