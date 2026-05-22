from django.contrib import admin
from .models import Session, Question, Response, ResponseMetrics, ResponseVector


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ['title', 'survey_id', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['title']


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'session', 'order_num']
    list_filter = ['session']


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ['respondent_id', 'question', 'created_at', 'warning']
    list_filter = ['question__session']
    search_fields = ['respondent_id']


@admin.register(ResponseMetrics)
class MetricsAdmin(admin.ModelAdmin):
    list_display = ['response', 'fluency_norm', 'originality_norm',
                    'lexical_diversity_norm', 'thematic_flexibility_norm']
    list_filter = ['response__question__session']


@admin.register(ResponseVector)
class VectorAdmin(admin.ModelAdmin):
    list_display = ['response']
