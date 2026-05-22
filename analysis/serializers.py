from rest_framework import serializers
from .models import Session, Question, Response, ResponseMetrics
from .nlp.profile_builder import label


class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['id', 'text', 'order_num']


class SessionSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Session
        fields = ['id', 'survey_id', 'title', 'created_at', 'status', 'questions']


class SessionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Session
        fields = ['survey_id', 'title', 'status']


class QuestionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['text', 'order_num']


class ResponseInputSerializer(serializers.Serializer):
    question_id = serializers.UUIDField()
    respondent_id = serializers.CharField(max_length=100)
    text = serializers.CharField(min_length=1)


class MetricsSerializer(serializers.ModelSerializer):
    labels = serializers.SerializerMethodField()

    class Meta:
        model = ResponseMetrics
        exclude = ['id', 'response']

    def get_labels(self, obj):
        return {
            'fluency': label(obj.fluency_norm),
            'originality': label(obj.originality_norm),
            'lexical_diversity': label(obj.lexical_diversity_norm),
            'thematic_flexibility': label(obj.thematic_flexibility_norm),
        }


class ProfileSerializer(serializers.Serializer):
    respondent_id = serializers.CharField()
    session_id = serializers.UUIDField()
    responses = serializers.ListField()
