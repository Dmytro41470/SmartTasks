import psycopg2
from confing import Config
import sys

class Database:
    def __init__(self, connection_string=None):
        self.connection_string = connection_string or Config.DATABASE_URL
        self.conn = None
        self.cursor = None
    def connect(self):
        try:
            self.conn = psycopg2.connect(self.connection_string)
            self.cursor = self.conn.cursor()
            print("Соединение с базой данных установлено")
        except Exception as e:
            print("Ошибка подключения к базе данных: {e}")
            sys.exit(1)
    def create_tables(self):
        try:
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                department VARCHAR(50) NOT NULL,
                hire_date DATE NOT NULL,
                salary DECIMAL(10,2) NOT NULL                    
        )
    """)
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                description TEXT,
                start_date DATE NOT NULL,
                deadline DATE NOT NULL,
                budget DECIMAL(12,2) NOT NULL,
                status VARCHAR(20) CHECK (status IN ('active', 'completed', 'on_hold')) NOT NULL
        )
    """)
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id SERIAL PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                description TEXT,
                project_id INTEGER REFERENCES projects(id) NOT NULL,
                assignee_id INTEGER REFERENCES employees(id) NOT NULL,
                priority VARCHAR(10) CHECK (priority IN ('low', 'medium', 'high', 'critical')) NOT NULL,
                estimated_hours DECIMAL(5,2) NOT NULL,
                actual_hours DECIMAL(5,2),
                status VARCHAR(20) CHECK (status IN ('todo', 'in_progress', 'review', 'done')) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP
        )                     
    """)
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS task_time_logs (
                id SERIAL PRIMARY KEY,
                task_id INTEGER REFERENCES tasks(id) NOT NULL,
                employee_id INTEGER REFERENCES employees(id) NOT NULL,
                start_time TIMESTAMP NOT NULL,
                end_time TIMESTAMP NOT NULL,
                description TEXT
        )
    """)
            self.conn.commit()
            print("Таблицы успешно созданы")        
        except Exception as e:
            print("Ошибка при создание таблицы: {e}")
            raise
    def drop_tables(self):
        try:
            self.cursor.execute("DROP TABLE IF EXISTS employees CASCADE")
            self.cursor.execute("DROP TABLE IF EXISTS projects CASCADE")
            self.cursor.execute("DROP TABLE IF EXISTS tasks CASCADE")
            self.cursor.execute("DROP TABLE IF EXISTS task_time_logs CASCADE")
            self.conn.commit()
            print("Успешно удалены все таблицы")
        except Exception as e:
            print(f"Ошибка при удалении таблиц: {e}")
            self.conn.rollback()
            raise
    def close(self):
        if self.cursor:
            self.cursor.close()
            self.cursor = None
        if self.conn:
            self.conn.close()
            self.conn = None
        print("Соединение с базой данных закрыто")
