from app.database import Database
from app.seed_data import SeedData
from app.analytics import Analytics
from app.operations import Operations
from datetime import datetime
from app.reports import Reports

def print_header(title):
    print('\n' + '='*60)
    print(f"{title:^60}")
    print("-"*60)

def print_subheader(title):
    print('\n' + '='*40)
    print(f"{title}")
    print('-'*40)

def connect_database():
    print_subheader("Инициализация базы данных")
    try:
        db = Database()
        db.connect()
        db.create_tables()
        print("База данных готова")
        db.close()
        return True
    except Exception as e:
        print("Ошибка: {e}")
        return False
    
def seed_database():
    try:
        seed = SeedData()
        seed.seed_employees()
        seed.seed_projects()
        seed.seed_tasks()
        seed.seed_time_logs()
        seed.close()
        print("Тестовые данные добавлены")
        return True
    except Exception as e:
        print(f"Ошибка: {e}")
        return False

def run_analytics():
    print_subheader("Аналитика базы данных")
    try:
        analy = Analytics()

        print('\n Статистика по сотруднику ID 1:')
        analy.get_employee_performance()
        print('\n Анализ проекта ID 1:')
        analy.get_project_burn_down()
        print('\n Отчет по отделу "Разработка":')
        analy.get_department_report()
        analy.close()
        print("Аналитика успешно пройшла")
        return True
    except Exception as e:
        print(f"Ошибка: {e}")
        return False

def run_operations():
    print_subheader("Тестирование операций")
    try:
        ops = Operations()
        task_data = {
            'title': 'Тестовая задача',
            'project_id': 1,
            'assignee_id': 1,
            'priority': 'medium',
            'estimated_hours': 8
        }
        print('\n Создание задачи:')
        result = ops.assign_task(task_data)
        if 'task_id' in result:
            print(f"Задача создана с ID: {result['task_id']}")

            print("\n Обновление статуса:")
            update_result = ops.update_task_status(result['task_id'], 'in_progress')
            if 'success' in update_result:
                print(f"Статус обновлен на 'in_progress'")
        
        print("\n Логирование времени:")
        log_result = ops.log_work_time(
            task_id=1,
            employee_id=1,
            start_time='2026-02-01 10:00:00',
            end_time='2027-02-01 12:00:00',
            description='Работа над задачей'
        )
        if 'log_id' in log_result:
            print(f"Запись времени создана с ID: {log_result['log_id']}")
        
        print("\n📋 Просроченные задачи:")
        overdue = ops.get_overdue_tasks()
        print(f"   ✅ Найдено: {overdue.get('count', 0)}")
        
        print("\n📋 Критические задачи:")
        critical = ops.get_high_priority_tasks()
        print(f"   ✅ Найдено: {critical.get('count', 0)}")

        ops.close()
        print("\nВсе операции успешно выполнены")
        return True
    except Exception as e:
        print(f"Ошибка: {e}")
        return False
    
def run_reports():
    print_subheader("Генерация отчетов")
    try:
        rep = Reports()

        print("\n Еженедельный отчет по проектам:")
        rep.weekly_project_report()

        print("\n Анализ загруженности сотрудников:")
        rep.employee_workload_report()

        print("\n Прогноз завершения проектов:")
        rep.project_forecast_report()

        print("\n Генерация всех отчетов:")
        rep.generate_all_reports()

        print("\n Сохранение репортов в файле:")
        rep.save_report_to_file()
        rep.close()
        return True
    except Exception as e:
        print(f"Ошибка: {e}")
        return False

def run_validations():
    print_subheader("Запуск валидаций")
    try:
        rep = Reports()

        print("\n Валидация дат:")
        rep.validate_date('2026-02-01', 'дата начала')
        rep.validate_date("2027-02-01", 'дата окончания')

        print("\n Валидация чисел:")
        rep.validate_number(100, 'количество')
        rep.validate_number(50.5, 'процент')

        print("\n Валидация email:")
        rep.validate_email('test@gmail.com', 'тестовый email')
        rep.validate_email('ivan.petrov@gmail.com', 'email сотрудника')

        print("\n Валидация приоритетов:")
        rep.validate_priority('high', 'приоритет задачи')
        rep.validate_priority("critical", 'критический приоритет')

        print("\n Валидация статусов:")
        rep.validate_status('done', 'статус задачи', ['todo', 'in_progress', 'review', 'done'])
        rep.validate_status('active', 'статус проекта', ['active', 'completed', 'on_hold'])

        print("\n Валидация зарплат:")
        rep.validate_salary(120000, 'зарплата Ивана Петрова')
        rep.validate_salary(75000, 'зарплата Павла Федорова')

        print("\n Валидация часов:")
        rep.validate_hours(8, 'оценочные часы', allow_zero=False)
        rep.validate_hours(2.5, 'фактические часы')

        print("\n Валидация имен:")
        rep.validate_name('Иван Петров', 'имя сотрудника', min_length=2)
        rep.validate_name("Мария Сидорова", "имя сотрудника")

        print("\n Валидация отделов:")
        rep.validate_department("Разработка", "отдел разработки")
        rep.validate_department("Тестирование", "отдел тестирования")

        rep.close()
        print("\n Все валидации выполнены")
        return True
    except Exception as e:
        print(f"Ошибка: {e}")
        return False

def run_full_cycle():
    print_subheader("ПОЛНЫЙ ЦИКЛ РАБОТЫ")
    
    steps = [
        ("1. Инициализация БД", connect_database),
        ("2. Заполнение данными", seed_database),
        ("3. Аналитика", run_analytics),
        ("4. Операции", run_operations),
        ("5. Отчеты", run_reports),
        ("6. Валидации", run_validations)
    ]
    
    for step_name, step_func in steps:
        print(f"\n {step_name}")
        if not step_func():
            print(f"❌ Ошибка на шаге {step_name}")
            return False
    
    print_header("✅ ПОЛНЫЙ ЦИКЛ УСПЕШНО ЗАВЕРШЕН")
    return True

def show_menu():
    print_header("СИСТЕМА УПРАВЛЕНИЯ ЗАДАЧАМИ")
    print("""
    1. Инициализация базы данных
    2. Заполнение тестовыми данными
    3. Аналитика
    4. Операции
    5. Отчеты
    6. Валидации
    7. Полный цикл (все шаги)
    8. Тестирование операций (упрощенно)
    9. Показать это меню
    0. Выход
    """)
    print("-"*60)

def main():
    while True:
        show_menu()
        
        choice = input("👉 Выберите действие (0-9): ").strip()
        
        if choice == '1':
            connect_database()
        
        elif choice == '2':
            seed_database()
        
        elif choice == '3':
            run_analytics()
        
        elif choice == '4':
            run_operations()
        
        elif choice == '5':
            run_reports()
        
        elif choice == '6':
            run_validations()
        
        elif choice == '7':
            run_full_cycle()
        
        elif choice == '8':
            print_subheader("Упрощенное тестирование операций")
            ops = Operations()
            
            print("\n📋 Просроченные задачи:")
            overdue = ops.get_overdue_tasks()
            print(f"   Найдено: {overdue.get('count', 0)}")
            
            print("\n📋 Критические задачи:")
            critical = ops.get_high_priority_tasks()
            print(f"   Найдено: {critical.get('count', 0)}")
            
            ops.close()
            print("\n✅ Тестирование завершено")
        
        elif choice == '9':
            continue  
        
        elif choice == '0':
            print_header(" ДО СВИДАНИЯ!")
            break
        
        else:
            print(" Неверный выбор. Пожалуйста, выберите 0-9")
        
        input("\n⏎ Нажмите Enter чтобы продолжить...")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")



















if __name__ == "__main__":
    connect_database()