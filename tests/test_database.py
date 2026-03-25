import pytest
import psycopg2
from app.database import Database
from unittest.mock import Mock, patch, MagicMock

class TestDatabase:
    
    def setup_method(self):
        self.db = Database()
    
    def teardown_method(self):
        try:
            self.db.close()
        except:
            pass

    def test_initialization(self):
        print("\n1. Тест инициализации:")
        assert self.db is not None
        assert self.db.connection_string is not None
        assert self.db.conn is None
        assert self.db.cursor is None
        print("   ✅ Объект Database создан корректно")

    @patch('psycopg2.connect')
    def test_connect_success(self, mock_connect):
        print("\n2. Тест успешного подключения:")

        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        self.db.connect()

        mock_connect.assert_called_once_with(self.db.connection_string)
        assert self.db.conn == mock_conn
        assert self.db.cursor == mock_cursor
        print("   ✅ Подключение выполнено успешно")

    @patch('psycopg2.connect')
    def test_connect_failure(self, mock_connect):
        print("\n3. Тест ошибки подключения:")

        mock_connect.side_effect = Exception("Connection error")

        with pytest.raises(SystemExit):
            self.db.connect()
        
        print("   ✅ Ошибка подключения обработана корректно")

    @patch('psycopg2.connect')
    def test_create_tables(self, mock_connect):
        """Тест создания таблиц"""
        print("\n4. Тест создания таблиц:")

        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        self.db.connect()

        self.db.create_tables()

        assert mock_cursor.execute.call_count == 4
        mock_conn.commit.assert_called_once()
        print("   ✅ Все 4 таблицы созданы")

    @patch('psycopg2.connect')
    def test_create_employees_table_sql(self, mock_connect):
        print("\n5. Тест SQL для employees:")

        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        self.db.connect()
        self.db.create_tables()

        args, kwargs = mock_cursor.execute.call_args_list[0]
        sql = args[0]

        assert "CREATE TABLE IF NOT EXISTS employees" in sql
        assert "id SERIAL PRIMARY KEY" in sql
        assert "name VARCHAR(100) NOT NULL" in sql
        assert "email VARCHAR(100) UNIQUE NOT NULL" in sql
        assert "department VARCHAR(50) NOT NULL" in sql
        assert "hire_date DATE NOT NULL" in sql
        assert "salary DECIMAL(10,2) NOT NULL" in sql
        print("   ✅ SQL для employees корректен")

    @patch('psycopg2.connect')
    def test_create_projects_table_sql(self, mock_connect):
        print("\n6. Тест SQL для projects:")
        
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        self.db.connect()
        self.db.create_tables()

        args, kwargs = mock_cursor.execute.call_args_list[1]
        sql = args[0]
        
        assert "CREATE TABLE IF NOT EXISTS projects" in sql
        assert "id SERIAL PRIMARY KEY" in sql
        assert "name VARCHAR(100) NOT NULL" in sql
        assert "description TEXT" in sql
        assert "start_date DATE NOT NULL" in sql
        assert "deadline DATE NOT NULL" in sql
        assert "budget DECIMAL(12,2) NOT NULL" in sql
        assert "status VARCHAR(20)" in sql
        assert "CHECK (status IN ('active', 'completed', 'on_hold'))" in sql
        print("   ✅ SQL для projects корректен")

    @patch('psycopg2.connect')
    def test_create_tasks_table_sql(self, mock_connect):
        print("\n7. Тест SQL для tasks:")
        
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        self.db.connect()
        self.db.create_tables()

        args, kwargs = mock_cursor.execute.call_args_list[2]
        sql = args[0]
        
        assert "CREATE TABLE IF NOT EXISTS tasks" in sql
        assert "id SERIAL PRIMARY KEY" in sql
        assert "title VARCHAR(200) NOT NULL" in sql
        assert "description TEXT" in sql
        assert "project_id INTEGER REFERENCES projects(id) NOT NULL" in sql
        assert "assignee_id INTEGER REFERENCES employees(id) NOT NULL" in sql
        assert "priority VARCHAR(10)" in sql
        assert "CHECK (priority IN ('low', 'medium', 'high', 'critical'))" in sql
        assert "estimated_hours DECIMAL(5,2) NOT NULL" in sql
        assert "actual_hours DECIMAL(5,2)" in sql
        assert "status VARCHAR(20)" in sql
        assert "CHECK (status IN ('todo', 'in_progress', 'review', 'done'))" in sql
        assert "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP" in sql
        assert "completed_at TIMESTAMP" in sql
        print("   ✅ SQL для tasks корректен")

    @patch('psycopg2.connect')
    def test_create_time_logs_table_sql(self, mock_connect):
        """Тест SQL запроса для создания таблицы task_time_logs"""
        print("\n8. Тест SQL для task_time_logs:")
        
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        self.db.connect()
        self.db.create_tables()

        args, kwargs = mock_cursor.execute.call_args_list[3]
        sql = args[0]
        
        assert "CREATE TABLE IF NOT EXISTS task_time_logs" in sql
        assert "id SERIAL PRIMARY KEY" in sql
        assert "task_id INTEGER REFERENCES tasks(id) NOT NULL" in sql
        assert "employee_id INTEGER REFERENCES employees(id) NOT NULL" in sql
        assert "start_time TIMESTAMP NOT NULL" in sql
        assert "end_time TIMESTAMP NOT NULL" in sql
        assert "description TEXT" in sql
        print("   ✅ SQL для task_time_logs корректен")

    @patch('psycopg2.connect')
    def test_create_tables_error(self, mock_connect):
        print("\n9. Тест ошибки при создании таблиц:")
        
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("SQL Error")
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        self.db.connect()
        
        with pytest.raises(Exception) as exc_info:
            self.db.create_tables()
        
        assert "SQL Error" in str(exc_info.value)
        print("   ✅ Ошибка при создании таблиц обработана")

    @patch('psycopg2.connect')
    def test_drop_tables(self, mock_connect):
        print("\n10. Тест удаления таблиц:")
        
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        self.db.connect()
        self.db.drop_tables()

        assert mock_cursor.execute.call_count == 4

        calls = mock_cursor.execute.call_args_list
        assert "DROP TABLE IF EXISTS employees CASCADE" in calls[0][0][0]
        assert "DROP TABLE IF EXISTS projects CASCADE" in calls[1][0][0]
        assert "DROP TABLE IF EXISTS tasks CASCADE" in calls[2][0][0]
        assert "DROP TABLE IF EXISTS task_time_logs CASCADE" in calls[3][0][0]
        
        print("   ✅ Все таблицы удалены")

    # ИСПРАВЛЕНО: Упрощен side_effect для вызова исключения
    @patch('psycopg2.connect')
    def test_drop_tables_error(self, mock_connect):
        print("\n11. Тест ошибки при удалении таблиц:")
        
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("Drop error")
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        self.db.connect()
        
        with pytest.raises(Exception) as exc_info:
            self.db.drop_tables()
        
        assert "Drop error" in str(exc_info.value)
        print("   ✅ Ошибка при удалении таблиц обработана")

    # ИСПРАВЛЕНО: Создан отдельный экземпляр Database и явно установлены атрибуты
    @patch('psycopg2.connect')
    def test_close(self, mock_connect):
        print("\n12. Тест закрытия соединения:")
        
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        db = Database()
        db.conn = mock_conn
        db.cursor = mock_cursor
        
        assert db.cursor is not None
        assert db.conn is not None
        print("   ✅ После подключения cursor и conn не None")
        
        db.close()
        
        mock_cursor.close.assert_called_once()
        mock_conn.close.assert_called_once()
        
        assert db.cursor is None
        assert db.conn is None
        print("   ✅ Соединение закрыто корректно")

    # ИСПРАВЛЕНО: Явно установлены атрибуты в None
    def test_close_without_connection(self):
        print("\n13. Тест закрытия без подключения:")
        
        db = Database()
        db.conn = None
        db.cursor = None
        
        db.close()
        print("   ✅ close работает без активного соединения")
    
    @patch('psycopg2.connect')
    def test_create_tables_twice(self, mock_connect):
        print("\n14. Тест повторного создания таблиц:")
        
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        self.db.connect()

        self.db.create_tables()
        self.db.create_tables()

        assert mock_cursor.execute.call_count == 8
        print("   ✅ Повторное создание таблиц работает")

if __name__ == "__main__":
    pytest.main(["-v", "-s"])

    
    @patch('psycopg2.connect')
    def test_create_tables_twice(self, mock_connect):
        print("\n14. Тест повторного создания таблиц:")
        
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        self.db.connect()

        self.db.create_tables()
        self.db.create_tables()

        assert mock_cursor.execute.call_count == 8
        print("   ✅ Повторное создание таблиц работает")

if __name__ == "__main__":
    pytest.main()