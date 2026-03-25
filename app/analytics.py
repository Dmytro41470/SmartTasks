from app.database import Database

class Analytics:
    def __init__(self):
        self.db = Database()
        self.db.connect()
    
    def close(self):
        self.db.close()
    
    def get_employee_performance(self, employee_id=1, start_date='2024-01-01', end_date='2024-12-31'):
        """
        Статистика по сотруднику за период

        Args:
            employee_id (int): ID сотрудника (по умолчанию 1)
            start_date (str): Начало периода (гггг-мм-дд)
            end_date (str): Конец периода (гггг-мм-дд)
        
        Returns:
            dict: Статистика сотрудника
        """
        query = """
        SELECT
            COUNT(t.id) as total_tasks,
            COUNT(CASE WHEN t.status = 'done' THEN 1 END) as done_tasks,
            COALESCE(AVG(t.actual_hours), 0) as avg_hours,
            COALESCE(SUM(t.actual_hours), 0) as total_hours,
            COALESCE(SUM(t.estimated_hours), 0) as estimated_hours
        FROM employees e
        LEFT JOIN tasks t ON e.id = t.assignee_id
        WHERE e.id = %s
        """
        
        try:
            self.db.cursor.execute(query, (employee_id,))
            result = self.db.cursor.fetchone()
            
            if result:
                total_tasks = result[0] or 0
                done_tasks = result[1] or 0
                avg_hours = result[2] or 0
                total_hours = result[3] or 0
                estimated_hours = result[4] or 0

                efficiency = 0
                if estimated_hours > 0:
                    efficiency = (total_hours / estimated_hours) * 100

                completion_rate = 0
                if total_tasks > 0:
                    completion_rate = (done_tasks / total_tasks) * 100

                result_data = {
                    "employee_id": employee_id,
                    "total_tasks": total_tasks,
                    "completed_tasks": done_tasks,
                    'completion_rate': round(completion_rate, 1),
                    "avg_hours": round(float(avg_hours), 1),
                    "total_hours": round(float(total_hours), 1),
                    "estimated_hours": round(float(estimated_hours), 1),
                    'efficiency': round(efficiency, 1),
                    'period': f'{start_date} - {end_date}'
                }

                print("\n" + "="*50)
                print("АНАЛИТИКА СОТРУДНИКА")
                print("="*50)
                print(f"Сотрудник ID: {employee_id}")
                print(f"Период: {start_date} - {end_date}")
                print(f"Всего задач: {total_tasks}")
                print(f"Выполнено задач: {done_tasks}")
                print(f"Процент выполнения: {round(completion_rate, 1)}%")
                print(f"Среднее время на задачу: {round(float(avg_hours), 1)} ч")
                print(f"Общее отработанное время: {round(float(total_hours), 1)} ч")
                print(f"Оценочное время: {round(float(estimated_hours), 1)} ч")
                print(f"Эффективность (факт/оценка): {round(efficiency, 1)}%")
                print("="*50)
                
                return result_data

            print(f"\n Сотрудник с ID {employee_id} не найден")
            return {
                'employee_id': employee_id,
                'total_tasks': 0,
                'completed_tasks': 0,
                'completion_rate': 0,
                'avg_hours': 0,
                'total_hours': 0,
                'estimated_hours': 0,
                'efficiency': 0
            }
        
        except Exception as e:
            print(f"\n Ошибка в get_employee_performance: {e}")
            return {
                'employee_id': employee_id,
                'total_tasks': 0,
                'completed_tasks': 0,
                'completion_rate': 0,
                'avg_hours': 0,
                'total_hours': 0,
                'estimated_hours': 0,
                'efficiency': 0
            }
    
    def get_project_burn_down(self, project_id=1):
        """
        Аналитика прогресса проекта
        
        Args:
            project_id (int): ID проекта (по умолчанию 1)
        
        Returns:
            dict: Аналитика проекта
        """
        query = """
        SELECT  
            p.name,
            COUNT(t.id) as total_tasks,
            COUNT(CASE WHEN t.status = 'done' THEN 1 END) as done_tasks,
            COALESCE(SUM(t.estimated_hours), 0) as estimated,
            COALESCE(SUM(t.actual_hours), 0) as actual,
            p.deadline,
            p.budget,
            p.start_date
        FROM projects p
        LEFT JOIN tasks t ON p.id = t.project_id
        WHERE p.id = %s
        GROUP BY p.id, p.name, p.deadline, p.budget, p.start_date
        """
        
        try:
            self.db.cursor.execute(query, (project_id,))
            result = self.db.cursor.fetchone()
            
            if result:
                project_name = result[0] or 'Неизвестно'
                total_tasks = result[1] or 0
                done_tasks = result[2] or 0
                estimated_hours = result[3] or 0
                actual_hours = result[4] or 0
                deadline = result[5]
                budget = result[6] or 0
                start_date = result[7]

                completion_rate = 0
                if total_tasks > 0:
                    completion_rate = (done_tasks / total_tasks) * 100

                time_efficiency = 0
                if estimated_hours > 0:
                    time_efficiency = (actual_hours / estimated_hours) * 100

                from datetime import datetime
                days_remaining = 0
                if deadline:
                    today = datetime.now().date()
                    if isinstance(deadline, str):
                        deadline = datetime.strptime(deadline, '%Y-%m-%d').date()
                    days_remaining = (deadline - today).days
                
                hourly_rate = 5000  
                actual_cost = (actual_hours * hourly_rate) if actual_hours else 0
                budget_usage = 0
                if budget and budget > 0:
                    budget_usage = (actual_cost / budget) * 100
                
                result_data = {
                    'project_id': project_id,
                    'project_name': project_name,
                    'total_tasks': total_tasks,
                    'completed_tasks': done_tasks,
                    'completion_rate': round(completion_rate, 1),
                    'estimated_hours': round(estimated_hours, 1),
                    'actual_hours': round(actual_hours, 1),
                    'deadline': deadline,
                    'start_date': start_date,
                    'budget': budget,
                    'time_efficiency': round(time_efficiency, 1),
                    'actual_cost': round(actual_cost, 2),
                    'budget_usage': round(budget_usage, 1),
                    'days_remaining': days_remaining if days_remaining > 0 else 0,
                    'remaining_tasks': total_tasks - done_tasks
                }
                
                print("\n" + "="*50)
                print("АНАЛИТИКА ПРОЕКТА")
                print("="*50)
                print(f"Проект: {project_name}")
                print(f"Статус выполнения: {done_tasks}/{total_tasks} задач ({round(completion_rate, 1)}%)")
                print(f"Оставшиеся задачи: {total_tasks - done_tasks}")
                print(f"Время: {round(actual_hours, 1)}/{round(estimated_hours, 1)} ч ({round(time_efficiency, 1)}%)")
                print(f"Оставшееся время: {days_remaining if days_remaining > 0 else 0} дней")
                print(f"Бюджет: использовано {round(budget_usage, 1)}% ({round(actual_cost, 2)} грн)")
                print(f"Дата начала: {start_date}")
                print(f"Дедлайн: {deadline}")
                print("="*50)
                
                return result_data
            
            print(f"\n Проект с ID {project_id} не найден")
            return {
                'project_id': project_id,
                'project_name': 'Не найден',
                'total_tasks': 0,
                'completed_tasks': 0,
                'completion_rate': 0,
                'estimated_hours': 0,
                'actual_hours': 0
            }
            
        except Exception as e:
            print(f"\n Ошибка в get_project_burn_down: {e}")
            return {
                'project_id': project_id,
                'project_name': 'Ошибка',
                'total_tasks': 0,
                'completed_tasks': 0,
                'completion_rate': 0,
                'estimated_hours': 0,
                'actual_hours': 0
            }
    
    def get_department_report(self, department='Разработка', period='month'):
        """
        Отчет по отделу
        
        Args:
            department (str): Название отдела
            period (str): Период ('day', 'week', 'month', 'quarter', 'year')
        
        Returns:
            dict: Отчет по отделу
        """
        query = """
        SELECT
            COUNT(DISTINCT p.id) as active_projects,
            COUNT(t.id) as total_tasks,
            COUNT(CASE WHEN t.status = 'done' THEN 1 END) as done_tasks,
            COALESCE(SUM(t.estimated_hours), 0) as total_estimated_hours,
            COALESCE(SUM(t.actual_hours), 0) as total_actual_hours,
            COUNT(CASE WHEN t.priority = 'low' THEN 1 END) as low_tasks,
            COUNT(CASE WHEN t.priority = 'medium' THEN 1 END) as medium_tasks,
            COUNT(CASE WHEN t.priority = 'high' THEN 1 END) as high_tasks,
            COUNT(CASE WHEN t.priority = 'critical' THEN 1 END) as critical_tasks
        FROM employees e
        LEFT JOIN tasks t ON e.id = t.assignee_id
        LEFT JOIN projects p ON t.project_id = p.id
        WHERE e.department = %s AND p.status = 'active'
        """
        
        try:
            self.db.cursor.execute(query, (department,))
            result = self.db.cursor.fetchone()
            
            if result:
                active_projects = result[0] or 0
                total_tasks = result[1] or 0
                done_tasks = result[2] or 0
                total_estimated_hours = result[3] or 0
                total_actual_hours = result[4] or 0
                low_tasks = result[5] or 0
                medium_tasks = result[6] or 0
                high_tasks = result[7] or 0
                critical_tasks = result[8] or 0

                completion_rate = 0
                if total_tasks > 0:
                    completion_rate = (done_tasks / total_tasks) * 100

                performance = 0
                if total_estimated_hours > 0:
                    performance = (total_actual_hours / total_estimated_hours) * 100

                total_workload = total_actual_hours
                
                priority_distribution = {
                    'low': low_tasks,
                    'medium': medium_tasks,
                    'high': high_tasks,
                    'critical': critical_tasks
                }
                
                result_data = {
                    'department': department,
                    'period': period,
                    'active_projects': active_projects,
                    'total_tasks': total_tasks,
                    'completed_tasks': done_tasks,
                    'completion_rate': round(completion_rate, 1),
                    'total_estimated_hours': round(total_estimated_hours, 1),
                    'total_actual_hours': round(total_actual_hours, 1),
                    'total_workload': round(total_workload, 1),
                    'performance': round(performance, 1),
                    'priority_distribution': priority_distribution
                }
                
                print("\n" + "="*50)
                print("ОТЧЕТ ПО ОТДЕЛУ")
                print("="*50)
                print(f"Отдел: {department}")
                print(f"Период анализа: {period}")
                print(f"Количество активных проектов: {active_projects}")
                print(f"Общая нагрузка (часы): {round(total_workload, 1)} ч")
                print(f"Всего задач: {total_tasks}")
                print(f"Выполнено задач: {done_tasks} ({round(completion_rate, 1)}%)")
                print(f"Производительность отдела: {round(performance, 1)}%")
                print("\nРаспределение задач по приоритетам:")
                print(f"1) Критические: {critical_tasks}")
                print(f"2) Высокий: {high_tasks}")
                print(f"3) Средний: {medium_tasks}")
                print(f"4) Низкий: {low_tasks}")
                print("="*50)
                
                return result_data
            
            print(f"\n Отдел '{department}' не найден или нет активных проектов")
            return {
                'department': department,
                'period': period,
                'active_projects': 0,
                'total_tasks': 0,
                'completed_tasks': 0,
                'completion_rate': 0,
                'total_estimated_hours': 0,
                'total_actual_hours': 0,
                'total_workload': 0,
                'performance': 0,
                'priority_distribution': {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}
            }
            
        except Exception as e:
            print(f"\n Ошибка в get_department_report: {e}")
            return {
                'department': department,
                'period': period,
                'active_projects': 0,
                'total_tasks': 0,
                'completed_tasks': 0,
                'completion_rate': 0,
                'total_estimated_hours': 0,
                'total_actual_hours': 0,
                'total_workload': 0,
                'performance': 0,
                'priority_distribution': {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}
            }