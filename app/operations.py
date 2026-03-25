from app.database import Database
from datetime import datetime

class Operations:
    def __init__(self):
        self.db = Database()
        self.db.connect()
    
    def close(self):
        self.db.close()
    
    def assign_task(self, task_data):
        try:
            req_fields = ['title', 'project_id', 'assignee_id', 'priority', 'estimated_hours']
            for field in req_fields:
                if field not in task_data:
                    return {'error': f'Отсуствует обязательное поле: {field}'}
            
            self.db.cursor.execute("SELECT id FROM projects WHERE id = %s", (task_data['project_id'],))
            if not self.db.cursor.fetchone():
                return {'error': f"Проект с ID {task_data['project_id']} не найден"}
            
            self.db.cursor.execute("SELECT id FROM employees WHERE id = %s", (task_data['assignee_id'],))
            if not self.db.cursor.fetchone():
                return {'error': f"Сотрудник с ID {task_data['assignee_id']} не найден"}
            
            query = """
            INSERT INTO tasks (title, description, project_id, assignee_id, priority, estimated_hours, status, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """

            values = (
                task_data['title'],
                task_data.get('description', ''),
                task_data['project_id'],
                task_data['assignee_id'],
                task_data['priority'],
                task_data['estimated_hours'],
                task_data.get('status', 'todo'),
                datetime.now()
            )

            self.db.cursor.execute(query, values)
            task_id = self.db.cursor.fetchone()[0]
            self.db.conn.commit()

            return {'success': True, 'task_id': task_id}
        
        except Exception as e:
            self.db.conn.rollback()
            return {'error': f"Ошибка при создании задачи: {str(e)}"}

        
    def update_task_status(self, task_id, new_status):
        try:
            self.db.cursor.execute("SELECT id FROM tasks WHRE id = %s", (task_id,))
            if not self.db.cursor.fetchone():
                return {'error': f"Задача с ID {task_id} не найдена"}
            
            valid_statuses = ['todo', 'in_progress', 'review', 'done']
            if new_status not in valid_statuses:
                return {'error': f"Неверный статус, допустимые значения: {valid_statuses}"}
            
            query = 'UPDATE tasks SET status = %s WHERE id = %s'
            if new_status == 'done':
                query = 'UPDATE tasks SET status = %s, completed_at = %s WHERE id = %s'

                self.db.cursor.execute(query, (new_status, datetime.now(), task_id))
            
            else:
                self.db.cursor.execute(query, (new_status, task_id))
            
            self.db.conn.commit()
            return {'success': True, 'task_id': task_id, 'new_status': new_status}
        
        except Exception as e:
            return {'error': f"Ошибка при обновлении статуса: {str(e)}"}
        
    def log_work_time(self, task_id, employee_id, start_time, end_time, description=''):
        try:
            self.db.cursor.execute('SELECT id FROM tasks WHeRE id = %s', (task_id,))
            if not self.db.cursor.fetchone():
                return {'error': f"Задача с ID {task_id} не найдена"}
            
            self.db.cursor.execute("SELECT id FROM employees WHERE id = %s", (employee_id,))
            if not self.db.cursor.fetchone():
                return {'error': f"Сотрудник с ID {employee_id} не найден"}
            
            if start_time >= end_time:
                return {'error': "Время окончания должно быть позже времени начала"}
            
            query = """
            INSERT INTO task_time_logs (task_id, employee_id, start_time, end_time, description)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
            """

            self.db.cursor.execute(query, (task_id, employee_id, start_time, end_time, description))
            log_id = self.db.cursor.fetchone()[0]
            self.db.conn.commit()
            
            return {'success': True, 'log_id': log_id}
            
        except Exception as e:
            return {'error': f'Ошибка при логировании времени: {str(e)}'}
    
    def get_overdue_tasks(self):
        try:
            query = """
            SELECT 
                t.id,
                t.title,
                e.name as employee_name,
                p.name as project_name, 
                t.deadline,
                t.priority,
                t.status
            FROM tasks t
            JOIN employees e ON t.assignee_id = e.id
            JOIN projects p ON t.project_id = p.id
            WHERE t.status != 'done'
                AND t.deadline < CURRENT_DATE
                AND p.status = 'active'
            ORDER BY t.priority, t.deadline
            """

            self.db.cursor.execute(query)
            results = self.db.cursor.fetchall()

            tasks = []
            for row in results:
                tasks.append({
                    'task_id': row[0],
                    'title': row[1],
                    'employee': row[2],
                    'project': row[3],
                    'deadline': row[4],
                    'priority': row[5],
                    'status': row[6]
                })
            
            return {'success': True, 'tasks': tasks, 'count': len(tasks)}
        
        except Exception as e:
            return {'error': f"Ошибка при получении просроченных задач: {str(e)}"}
    
    def get_high_priority_tasks(self):
        try:
            query = '''
            SELECT
                t.id,
                t.tile,
                e.name as employee_name,
                e.department,
                p.name as project_name,
                t.priority,
                t.status,
                t.deadline
            FROM tasks t
            JOIN employees e ON t.assignee_id = e.id
            JOIN projects p ON t.project_id = e.id
            WHERE t.priority IN ("critical", 'high')
                AND t.status NOT IN ("done")
                AND p.status = 'active'
            ORDER BY
                CASE t.priority
                    WHEN 'critical' THEN 1
                    WHEN 'high' THEN 2
                END
            '''
        
            self.db.cursor.execute(query)
            results = self.db.cursor.fetchall()
            tasks = []
            for row in results:
                tasks.append({
                    'task_id': row[0],
                    'title': row[1],
                    'employee': row[2],
                    'department': row [3],
                    'project': row [4],
                    'priority': row [5],
                    'status': row[6],
                    'deadline': row[7]
                })
        
            return {'success': True, 'tasks': tasks, 'count': len(tasks)}
    
        except Exception as e:
            return {'error': f"Ошибка при получении критических задач: {str(e)}"}