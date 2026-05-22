# Creativity Analysis Subsystem

Подсистема анализа и оценки креативности на основе методов NLP и семантического анализа текстов.

Проект разработан в рамках выпускной квалификационной работы.

---

# Возможности

- обработка текстовых ответов пользователей
- предобработка текста
- вычисление метрик креативности
- анализ semantic similarity
- кластеризация ответов
- аналитика результатов

---

# Используемые технологии

## Backend
- Python
- Django
- Django REST Framework
- PostgreSQL
- Celery
- Redis

## NLP / ML
- spaCy
- sentence-transformers
- scikit-learn
- NumPy

---

# Основные метрики

## Fluency
Количество уникальных лемм в тексте.

## Originality
Средняя семантическая дистанция между embeddings ответа и ответами группы.

## Flexibility
Распределение embeddings по семантическим кластерам методом K-Means.

## MTLD
Показатель лексического разнообразия текста.

---

# Запуск проекта (Windows)

## 1. Клонирование репозитория

```bash
git clone https://github.com/ermilovad/creativity-analysis-subsystem.git
cd creativity-analysis-subsystem
```

## 2. Создание виртуального окружения

```bash
python -m venv .venv
```

## 3. Активация виртуального окружения

```bash
.venv\Scripts\activate
```

## 4. Установка зависимостей

```bash
pip install -r requirements.txt
```

## 5. Применение миграций

```bash
python manage.py migrate
```

## 6. Запуск Django-сервера

```bash
python manage.py runserver
```

После запуска приложение будет доступно по адресу:

```text
http://127.0.0.1:8000/
```
Проект не предназначен для полноценной психологической диагностики и используется как вспомогательный инструмент анализа текстовых данных.