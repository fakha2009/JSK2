"""
Главный скрипт для запуска и проверки всех кейсов JYSK с PostgreSQL.
Запускает все компоненты системы и проверяет их работоспособность.
"""
import os
import sys
import subprocess
import time
import json
from datetime import datetime
import asyncio
import asyncpg
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Добавляем корневую директорию в sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def print_header(title):
    """Вывод заголовка."""
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)

def print_success(message):
    """Вывод успешного сообщения."""

"""Скрипт для инициализации PostgreSQL базы данных."""
import asyncio
import asyncpg
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from models.base import Base
from core.config import settings

async def create_database():
    """Создание базы данных, если она не существует."""
    try:
        # Подключаемся к PostgreSQL без указания базы данных
        conn = await asyncpg.connect(
            host="localhost",
            port=5432,
            user="postgres",
            password="fakha",
            database="postgres"  # Подключаемся к стандартной базе postgres
        )
        
        # Проверяем существование базы данных
        exists = await conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1", 
            "jysk_db"
        )
        
        if not exists:
            # Создаем базу данных
            await conn.execute('CREATE DATABASE "jysk_db"')
            print("База данных 'jysk_db' успешно создана")
        else:
            print("База данных 'jysk_db' уже существует")
        
        await conn.close()
        
    except Exception as e:
        print(f"Ошибка при создании базы данных: {e}")
        raise

async def init_database():
    """Инициализация таблиц в базе данных."""
    try:
        # Сначала создаем базу данных
        await create_database()
        
        # Создаем асинхронный движок
        engine = create_async_engine(settings.DATABASE_URL, echo=True)
        
        # Создаем все таблицы
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        print("Таблицы успешно созданы")
        
        # Закрываем соединение
        await engine.dispose()
        
    except Exception as e:
        print(f"Ошибка при инициализации таблиц: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(init_database())