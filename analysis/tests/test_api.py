from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from analysis.models import Session, Question


class ResponseAPITest(APITestCase):

    def setUp(self):
        u = User.objects.create_user('test', password='test')
        r = self.client.post('/api/v1/token/', {'username': 'test', 'password': 'test'})
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + r.data['access'])
        sess = Session.objects.create(survey_id=1, title='t')
        self.q = Question.objects.create(session=sess, text='применения кирпича')

    def test_create_response(self):
        r = self.client.post('/api/v1/responses/', {
            'question_id': str(self.q.id),
            'respondent_id': 'r001',
            'text': 'кирпич как подставка как пресс-папье как ударный инструмент'
        })
        assert r.status_code == 201
        assert 'id' in r.data

    def test_no_auth(self):
        self.client.credentials()
        r = self.client.post('/api/v1/responses/', {})
        # endpoint публичный (AllowAny) — пустое тело → 400
        assert r.status_code == 400

    def test_missing_field(self):
        r = self.client.post('/api/v1/responses/', {'text': 'что-то'})
        assert r.status_code == 400

    def test_create_session(self):
        r = self.client.post('/api/v1/sessions/', {
            'survey_id': 2,
            'title': 'new',
            'status': 'active'
        })
        assert r.status_code == 201
        assert r.data['title'] == 'new'

    def test_get_session_detail(self):
        r = self.client.get(f'/api/v1/sessions/{self.q.session.id}/')
        assert r.status_code == 200
        assert r.data['id'] == str(self.q.session.id)

    def test_create_question(self):
        r = self.client.post(f'/api/v1/sessions/{self.q.session.id}/questions/', {
            'text': 'новый вопрос',
            'order_num': 2
        })
        assert r.status_code == 201
        assert r.data['text'] == 'новый вопрос'
