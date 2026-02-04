#!/usr/bin/env python3
"""
Скрипт для запуска JYSK проекта локально.
"""
import os
import sys
import subprocess
import asyncio
from pathlib import Path

def print_header(title):
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)

def print_success(message):
    print(f"✅ {message}")

def print_error(message):
    print(f"❌ {message}")

def print_info(message):
    print(f"ℹ️  {message}")

def check_python():
    """Проверяем версию Python."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print_error("Требуется Python 3.8+")
        return False
    print_success(f"Python {version.major}.{version.minor}.{version.micro} найден")
    return True

def create_venv():
    """Создаем виртуальное окружение."""
    if not Path("venv").exists():
        print_info("Создание виртуального окружения...")
        try:
            subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
            print_success("Виртуальное окружение создано")
            return True
        except subprocess.CalledProcessError:
            print_error("Не удалось создать виртуальное окружение")
            return False
    else:
        print_success("Виртуальное окружение уже существует")
        return True

def install_requirements():
    """Устанавливаем зависимости."""
    print_info("Установка зависимостей...")
    venv_python = "venv/Scripts/python.exe" if os.name == "nt" else "venv/bin/python"
    
    try:
        subprocess.run([venv_python, "-m", "pip", "install", "--upgrade", "pip"], check=True)
        subprocess.run([venv_python, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print_success("Зависимости установлены")
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Ошибка установки зависимостей: {e}")
        return False

def setup_env():
    """Настраиваем переменные окружения."""
    if not Path(".env").exists():
        print_info("Создание .env файла...")
        try:
            with open(".env.example", "r", encoding="utf-8") as f:
                env_content = f.read()
            
            with open(".env", "w", encoding="utf-8") as f:
                f.write(env_content)
            
            print_success(".env файл создан из .env.example")
            print_info("Отредактируйте .env файл при необходимости")
            return True
        except Exception as e:
            print_error(f"Ошибка создания .env файла: {e}")
            return False
    else:
        print_success(".env файл уже существует")
        return True

def init_database():
    """Инициализируем базу данных."""
    print_info("Инициализация базы данных...")
    venv_python = "venv/Scripts/python.exe" if os.name == "nt" else "venv/bin/python"
    
    try:
        result = subprocess.run([venv_python, "init_db_postgres.py"], check=True, capture_output=True, text=True)
        print_success("База данных инициализирована")
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Ошибка инициализации БД: {e}")
        print_info("Убедитесь что PostgreSQL запущен и доступен")
        return False

def seed_data():
    """Добавляем тестовые данные."""
    print_info("Добавление тестовых данных...")
    venv_python = "venv/Scripts/python.exe" if os.name == "nt" else "venv/bin/python"
    
    try:
        subprocess.run([venv_python, "seed_data_postgres.py"], check=True)
        print_success("Тестовые данные добавлены")
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Ошибка добавления данных: {e}")
        return False

def run_server():
    """Запускаем сервер."""
    print_info("Запуск сервера...")
    venv_python = "venv/Scripts/python.exe" if os.name == "nt" else "venv/bin/python"
    
    try:
        print_success("Сервер запускается...")
        print_info("API будет доступен по адресу: http://localhost:8000")
        print_info("API документация: http://localhost:8000/docs")
        print_info("Фронтенд: http://localhost:8000")
        print("\nНажмите Ctrl+C для остановки сервера\n")
        
        subprocess.run([venv_python, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"])
    except KeyboardInterrupt:
        print_info("\nСервер остановлен")
    except Exception as e:
        print_error(f"Ошибка запуска сервера: {e}")

def main():
    """Главная функция."""
    print_header("ЗАПУСК JYSK PROJECT")
    
    # Проверяем Python
    if not check_python():
        return
    
    # Создаем виртуальное окружение
    if not create_venv():
        return
    
    # Устанавливаем зависимости
    if not install_requirements():
        return
    
    # Настраиваем .env
    if not setup_env():
        return
    
    # Инициализируем БД
    if not init_database():
        print_info("Пропускаем инициализацию БД, попробуйте запустить с уже существующей БД")
    
    # Добавляем тестовые данные
    if not seed_data():
        print_info("Пропускаем добавление тестовых данных")
    
    # Запускаем сервер
    run_server()

if __name__ == "__main__":
    main()
