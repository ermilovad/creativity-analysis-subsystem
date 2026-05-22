import uuid
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Session',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('survey_id', models.IntegerField()),
                ('title', models.CharField(max_length=255)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('status', models.CharField(default='active', max_length=50)),
            ],
        ),
        migrations.CreateModel(
            name='Question',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('session', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='questions', to='analysis.session')),
                ('text', models.TextField()),
                ('order_num', models.IntegerField(default=0)),
            ],
            options={'ordering': ['order_num']},
        ),
        migrations.CreateModel(
            name='Response',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('question', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='responses', to='analysis.question')),
                ('respondent_id', models.CharField(max_length=100)),
                ('original_text', models.TextField()),
                ('lemmatized_text', models.JSONField(default=list)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('warning', models.CharField(blank=True, default='', max_length=255)),
            ],
        ),
        migrations.AddIndex(
            model_name='response',
            index=models.Index(fields=['question', 'respondent_id'], name='analysis_re_questio_idx'),
        ),
        migrations.CreateModel(
            name='ResponseMetrics',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('response', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='metrics', to='analysis.response')),
                ('fluency', models.FloatField(null=True)),
                ('lexical_diversity', models.FloatField(null=True)),
                ('originality', models.FloatField(null=True)),
                ('thematic_flexibility', models.FloatField(null=True)),
                ('fluency_norm', models.FloatField(null=True)),
                ('lexical_diversity_norm', models.FloatField(null=True)),
                ('originality_norm', models.FloatField(null=True)),
                ('thematic_flexibility_norm', models.FloatField(null=True)),
            ],
        ),
        migrations.CreateModel(
            name='ResponseVector',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('response', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='vector', to='analysis.response')),
                ('data', models.JSONField()),
            ],
        ),
    ]
