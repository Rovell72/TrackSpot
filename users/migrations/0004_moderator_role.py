from django.contrib.auth.hashers import make_password
from django.db import migrations, models


def apply_roles(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    Profile = apps.get_model('users', 'Profile')

    # все уже зарегистрированные «слушатели» становятся авторами
    Profile.objects.filter(role='listener').update(role='artist')

    # учётная запись модератора по умолчанию
    admin, created = User.objects.get_or_create(
        username='admin',
        defaults={'password': make_password('Admin12345A')},
    )
    if created:
        Profile.objects.update_or_create(user=admin, defaults={'role': 'moderator'})


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0003_alter_profile_role'),
    ]

    operations = [
        migrations.AlterField(
            model_name='profile',
            name='role',
            field=models.CharField(choices=[('artist', 'Автор'), ('moderator', 'Модератор')], default='artist', max_length=20, verbose_name='Уровень доступа'),
        ),
        migrations.RunPython(apply_roles, migrations.RunPython.noop),
    ]
