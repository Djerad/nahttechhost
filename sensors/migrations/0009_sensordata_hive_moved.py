from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('sensors', '0008_sensordata_weight'),
    ]

    operations = [
        migrations.AddField(
            model_name='sensordata',
            name='hive_moved',
            field=models.BooleanField(default=False),
        ),
    ]
