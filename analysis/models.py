import uuid
from django.db import models


class Session(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    survey_id = models.IntegerField()
    title = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50, default='active')

    def __str__(self):
        return self.title


class Question(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    order_num = models.IntegerField(default=0)

    class Meta:
        ordering = ['order_num']

    def __str__(self):
        return self.text[:60]


class Response(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='responses')
    respondent_id = models.CharField(max_length=100)
    original_text = models.TextField()
    lemmatized_text = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    warning = models.CharField(max_length=255, blank=True, default='')

    class Meta:
        indexes = [
            models.Index(fields=['question', 'respondent_id']),
        ]

    def __str__(self):
        return f'{self.respondent_id} / {self.question_id}'


class ResponseMetrics(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    response = models.OneToOneField(Response, on_delete=models.CASCADE, related_name='metrics')
    fluency = models.FloatField(null=True)
    lexical_diversity = models.FloatField(null=True)
    originality = models.FloatField(null=True)
    thematic_flexibility = models.FloatField(null=True)
    fluency_norm = models.FloatField(null=True)
    lexical_diversity_norm = models.FloatField(null=True)
    originality_norm = models.FloatField(null=True)
    thematic_flexibility_norm = models.FloatField(null=True)

    def __str__(self):
        return f'metrics/{self.response_id}'


class ResponseVector(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    response = models.OneToOneField(Response, on_delete=models.CASCADE, related_name='vector')
    data = models.JSONField()

    def __str__(self):
        return f'vec/{self.response_id}'
