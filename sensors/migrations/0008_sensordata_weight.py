from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('sensors', '0007_sensordata_latitude_sensordata_longitude'),
    ]

    operations = [
        migrations.AddField(
            model_name='sensordata',
            name='weight',
            field=models.FloatField(blank=True, null=True),
        ),
    ]
