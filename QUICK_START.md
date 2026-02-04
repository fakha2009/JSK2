# Быстрый запуск JYSK Project

## 🚀 Автоматический запуск (рекомендуется)

```bash
python run_project.py
```

Этот скрипт автоматически:
- Создаст виртуальное окружение
- Установит все зависимости
- Настроит .env файл
- Инициализирует базу данных
- Добавит тестовые данные
- Запустит сервер

## 📋 Ручной запуск

### 1. Создание виртуального окружения
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 2. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 3. Настройка переменных окружения
```bash
cp .env.example .env
# Отредактируйте .env файл при необходимости
```

### 4. Инициализация базы данных
```bash
python init_db_postgres.py
```

### 5. Добавление тестовых данных
```bash
python seed_data_postgres.py
```

### 6. Запуск сервера
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## 🌐 Доступ к приложению

После запуска:

- **API**: http://localhost:8000
- **API документация**: http://localhost:8000/docs
- **Фронтенд**: http://localhost:8000
- **Интерактивная документация**: http://localhost:8000/redoc

## 🐳 Docker запуск

```bash
docker-compose up -d
```

Доступ к сервисам:
- API: http://localhost:8000
- PGAdmin: http://localhost:5050
- Redis Commander: http://localhost:8081

## 📝 Что было очищено

Удалены бесполезные файлы:
- `venv/`, `.venv/` - виртуальные окружения
- `jysk.db` - старая SQLite база
- `static.zip` - архив статики
- `*report_*.json/csv/txt` - временные отчеты
- `price_parser.log` - лог файл
- Дублирующие скрипты инициализации

Добавлены полезные файлы:
- `.gitignore` - исключения для Git
- `gunicorn_conf.py` - конфигурация для production
- `run_project.py` - скрипт автоматического запуска
- Обновленный `requirements.txt` со всеми зависимостями

## ⚠️ Требования

- Python 3.8+
- PostgreSQL (для локального запуска)
- Docker (для Docker запуска)
