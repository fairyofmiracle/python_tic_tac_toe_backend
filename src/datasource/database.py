from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, scoped_session
import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла (файл лежит в src/, этот модуль — в src/datasource/)
_src_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env_path = os.path.join(_src_dir, '.env')
load_dotenv(dotenv_path=env_path, encoding='utf-8')

# Получаем DATABASE_URL из переменных окружения
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/tictactoe").strip()

# Создаем engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=False
)

# Используем scoped_session, чтобы у каждого запроса был свой экземпляр Session,
# а также чтобы можно было корректно сбрасывать состояние (rollback/close) после запроса.
SessionLocal = scoped_session(
    sessionmaker(autocommit=False, autoflush=False, bind=engine)
)

Base = declarative_base()
