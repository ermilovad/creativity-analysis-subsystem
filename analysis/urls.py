from django.urls import path
from . import views

api = [
    path('sessions/', views.SessionListView.as_view()),
    path('sessions/<uuid:pk>/', views.SessionDetailView.as_view()),
    path('sessions/<uuid:pk>/questions/', views.QuestionCreateView.as_view()),
    path('responses/', views.ResponseView.as_view()),
    path('profiles/<str:respondent_id>/', views.ProfileView.as_view()),
    path('analytics/sessions/<uuid:session_id>/', views.AnalyticsView.as_view()),
    path('analytics/sessions/<uuid:session_id>/export/', views.AnalyticsExportView.as_view()),
]

ui = [
    path('', views.dashboard, name='dashboard'),
    path('sessions/new/', views.session_form, name='session_form'),
    path('sessions/<uuid:pk>/', views.session_detail, name='session_detail'),
    path('sessions/<uuid:pk>/analytics/', views.analytics_view, name='analytics'),
    path('sessions/<uuid:pk>/profile/<str:respondent_id>/', views.profile_view, name='profile'),
    path('sessions/<uuid:pk>/profile/<str:respondent_id>/export/', views.profile_export_csv, name='profile_export'),
    path('survey/<uuid:session_id>/', views.survey_view, name='survey'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
