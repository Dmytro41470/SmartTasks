from datetime import datetime
from analytics import Analytics
from app.operations import Operations
from loguru import logger

class Reports:
    def __init__(self):
        self.analytics = Analytics()
        self.operations = Operations()
        logger.info("Reports инициализирован")

    def close(self):
        self.analytics.close()
        self.operations.close()
        logger.info("Reports закрыт")
    
    def validate_date(self, date_str, field_name="дата"):
        try:
            if date_str:
                if isinstance(date_str, datetime):
                    return True
                datetime.strptime(str(date_str), '%Y-%m-%d')
            return True
        except ValueError as e:
            logger.error(f"Ошибка валидации {field_name}: {date_str} - {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Неожиданная ошибка валидации {field_name}: {str(e)}")
            return False

    
    def validate_number(self, value, field_name='число'):
        try:
            if value is not None:
                float(value)
            return True
        except ValueError as e:
            logger.error(f"Ошибка валидации {field_name}: {value} - {str(e)}")
            return False
        except TypeError as e:
            logger.error(f"Неверный тип для {field_name}: {type(value)} - {str(e)}")
            return False   
        except Exception as e:
            logger.error(f"Неожиданная ошибка валидации {field_name}: {str(e)}")
            return False

    def validate_email(self, email, field_name="email"):
        try:
            if email is None:
                logger.error(f"{field_name} не может быть None")
                return False
            if not isinstance(email, str):
                logger.error(f"{field_name} должен быть строкой, получен {type(email)}")
                return False
            if "@" not in email:
                logger.error(f"{field_name} не содержит символ с @: {email}")
                return False
            logger.info(f"{field_name} успешно прошел валидацию: {email}")
            return True
        except Exception as e:
            logger.error(f"Неожидання ошибка валидации {field_name}: {str(e)}")
            return False
    
    def validate_priority(self, priority, field_name="приоритет задачи"):
        valid_priorities = ['low', 'medium', 'high', 'critical']
        try:
            if priority is None:
                logger.error(f"{field_name} не может быть None")
                return False
            
            if not isinstance(priority, str):
                logger.error(f"{field_name} должен быть строкой, получен {type(priority)}")
                return False
            
            priority_lower = priority.lower()

            if priority_lower not in valid_priorities:
                logger.error(f"{field_name} имеет недопустимое значение: '{priority}'. Допустимые значения: {valid_priorities}")
                return False

            logger.info(f"{field_name} корректен: {priority}")
            return True
            
        except Exception as e:
            logger.error(f"Неожиданная ошибка валидации {field_name}: {str(e)}")
            return False
    
    def validate_status(self, status, field_name="статус", valid_statuses=None):
        if valid_statuses is None:
            valid_statuses = ['todo', 'in_progress', 'review', 'done']
        try:
            if status is None:
                logger.error(f"{field_name} не может быть None")
                return False
            
            if not isinstance(status, str):
                logger.error(f"{field_name} должен быть строкой, получен {type(status)}")
                return False
            
            status_lower = status.lower()
            
            if status_lower not in valid_statuses:
                logger.error(f"{field_name} имеет недопустимое значение: '{status}'. Допустимые: {valid_statuses}")
                return False
            
            logger.info(f"{field_name} корректен: {status}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка валидации {field_name}: {str(e)}")
            return False

    def validate_salary(self, salary, field_name="зарплата"):
        try:
            if salary is None:
                logger.error(f"{field_name} не может быть None")
                return False
            
            if not isinstance(salary, (int, float)):
                logger.error(f"{field_name} должен быть числом, получен {type(salary)}")
                return False
            
            if salary <= 0:
                logger.error(f"{field_name} должна быть положительной: {salary}")
                return False
            
            if salary < 20000:
                logger.warning(f"{field_name} меньше МРОТ: {salary}")
            elif salary > 500000:
                logger.warning(f"{field_name} очень высокая: {salary}")
            
            return True
            
        except Exception as e:
            logger.error(f"Неожиданная ошибка валидации {field_name}: {str(e)}")
            return False

    def validate_hours(self, hours, field_name="часы", allow_zero=True):
        try:
            if hours is None:
                if allow_zero:
                    return True
                else:
                    logger.error(f"{field_name} не может быть None")
                    return False
            
            if not isinstance(hours, (int, float)):
                logger.error(f"{field_name} должен быть числом, получен {type(hours)}")
                return False
            
            if hours < 0:
                logger.error(f"{field_name} не могут быть отрицательными: {hours}")
                return False
            
            if hours == 0 and not allow_zero:
                logger.warning(f"{field_name} равны 0")
            
            if hours > 200:
                logger.warning(f"{field_name} больше 200: {hours}")
            
            return True
            
        except Exception as e:
            logger.error(f"Неожиданная ошибка валидации {field_name}: {str(e)}")
            return False

    def validate_name(self, name, field_name="имя", min_length=2, max_length=100):
        try:
            if name is None:
                logger.error(f"{field_name} не может быть None")
                return False
            
            if not isinstance(name, str):
                logger.error(f"{field_name} должен быть строкой, получен {type(name)}")
                return False
            
            if len(name.strip()) < min_length:
                logger.error(f"{field_name} слишком короткое: '{name}' (мин. {min_length} символов)")
                return False
            
            if len(name) > max_length:
                logger.error(f"{field_name} слишком длинное: {len(name)} > {max_length}")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Неожиданная ошибка валидации {field_name}: {str(e)}")
            return False

    def validate_department(self, department, field_name="отдел"):
        valid_departments = ['Разработка', 'Дизайн', 'Маркетинг', 'Аналитика', 'Тестирование']
        
        try:
            if department is None:
                logger.error(f"{field_name} не может быть None")
                return False
            
            if not isinstance(department, str):
                logger.error(f"{field_name} должен быть строкой, получен {type(department)}")
                return False
            
            if department not in valid_departments:
                logger.warning(f"{field_name} '{department}' не в списке стандартных отделов: {valid_departments}")
            
            return True
            
        except Exception as e:
            logger.error(f"Неожиданная ошибка валидации {field_name}: {str(e)}")
            return False

    def weekly_project_report(self):
        print("\n" + "="*60)
        print("ЕЖЕНЕДЕНЛЬНЫЙ ОТЧЕТ ПО ПРОЕКТАМ")
        print("="*60)
        print(f"Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}")
        print("-"*60)

        projects = [1, 2, 3, 4, 5]
        for project_id in projects:
            data = self.analytics.get_project_burn_down(project_id)
            if data and data.get('project_name') != 'Не найден':
                print(f"\n {data['project_name']}:")
                print(f" Задачи: {data['completed_tasks']}/{data['total_tasks']} ({data['completion_rate']}%)")
                print(f" Часы: {data['actual_hours']}/{data['estimated_hours']}")
                print(f"Дедлайн: {data['deadline']}")
    
    def employee_workload_report(self):
        print("\n" + "="*60)
        print("АНАЛИЗ ЗАГРУЖЕННОСТИ СОТРУДНИКОВ")
        print("="*60)

        employees = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        print(f"\nВсего сотрудников:{len(employees)}")
        print('-'*60)

        for emp_id in employees[:5]:
            data = self.analytics.get_employee_performance(emp_id)
            if data:
                workload = (data['total_hours'] / 160) * 100 if data['total_hours'] > 0 else 0
                status = 'Норма' if  workload < 100 else 'Перегрузка'   
                print(f"\nСотрудник ID {emp_id}:")
                print(f" Задач: {data['total_tasks']} (выполнено: {data['completed_tasks']})")
                print(f" Часов: {data['total_hours']} ({workload:.0f}%) - {status}")
    
    def project_forecast_report(self):
        print("\n" + "="*60)
        print('ПРОГНОЗ ЗАВЕРШЕНИЯ ПРОЕКТОВ')
        print("="*60)

        from datetime import datetime

        projects = [1, 2, 3, 4, 5]
        for project_id in projects:
            data = self.analytics.get_project_burn_down(project_id)
            if data and data.get('project_name') != "Не найден":
                remaining = data['total_tasks'] - data['completed_tasks']
                estimated_hours = float(data['estimated_hours']) if data["estimated_hours"] else 0 
                completion_rate = float(data['completion_rate']) if data['completion_rate'] else 0
                if completion_rate > 0:
                    days_needed = (remaining * estimated_hours / 8) / (completion_rate / 100)
                else:
                    days_needed = 0
                print(f"\n {data['project_name']}:")
                print(f" Прогресс: {completion_rate:.1f}%")
                print(f" Осталось задач: {remaining}")
                print(f" Примерно дней до завершения: {int(days_needed)}")
                
                if data.get("deadline"):
                    try:
                        if isinstance(data['deadline'], str):
                            deadline_date = datetime.strftime(data['deadline'], '%Y-%m-%d')
                        else:
                            deadline_date = data['deadline']
                        now = datetime.now()

                        if now > deadline_date:
                            print("Время вышло!")
                        elif now.day == deadline_date.day and now.month == deadline_date.month and now.year == deadline_date.year:
                            print("Время наступило!")
                        else:
                            period = deadline_date - now
                            hours_remaining = period.days * 24 + period.seconds // 3600
                            print(f"Осталось {hours_remaining} часов")
                    except Exception as e:
                        print(f" Дедлайн: {data['deadline']}")
            print(f" Дедлайн: {data['deadline']}")

    def generate_all_reports(self):
        print("\n" + '='*60)
        print("Все отчеты")
        print('='*60)

        self.weekly_project_report()
        self.employee_workload_report()
        self.project_forecast_report()

        return "Отчеты сгенерированы"

    def save_report_to_file(self, filename="report.txt"):
        report_text = self.generate_all_reports()
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        print(f" Отчет сохранен в файл: {filename}")
        return report_text