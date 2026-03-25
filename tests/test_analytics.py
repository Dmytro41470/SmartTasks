import pytest
from unittest.mock import MagicMock, patch
from app.analytics import Analytics
from datetime import datetime

class TestAnalytics:
    
    def setup_method(self):
        self.mock_db_patcher = patch('app.analytics.Database')
        self.mock_db_class = self.mock_db_patcher.start()

        self.mock_db_instance = MagicMock()
        self.mock_db_class.return_value = self.mock_db_instance

        self.analytics = Analytics()

        self.mock_db_instance.connect.assert_called_once()
    
    def teardown_method(self):
        self.analytics.close()
        self.mock_db_instance.close.assert_called_once()
        self.mock_db_patcher.stop()

    def test_initialization(self):
        print("\n1. Тест инициализации:")
        assert self.analytics is not None
        assert self.analytics.db == self.mock_db_instance
        print("   ✅ Analytics инициализирован корректно")

    def test_get_employee_performance_with_data(self):
        print("\n2. Тест get_employee_performance с данными:")
 
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor

        mock_cursor.fetchone.return_value = (10, 7, 5.5, 55.0, 60.0)

        result = self.analytics.get_employee_performance(employee_id=1)

        assert result['employee_id'] == 1
        assert result['total_tasks'] == 10
        assert result['completed_tasks'] == 7
        assert result['completion_rate'] == 70.0
        assert result['avg_hours'] == 5.5
        assert result['total_hours'] == 55.0
        assert result['estimated_hours'] == 60.0
        assert result['efficiency'] == 91.7  
        
        print("   ✅ Все поля рассчитаны корректно")

    def test_get_employee_performance_no_data(self):
        print("\n3. Тест get_employee_performance без данных:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor

        mock_cursor.fetchone.return_value = None
        
        result = self.analytics.get_employee_performance(employee_id=999)
        
        assert result['employee_id'] == 999
        assert result['total_tasks'] == 0
        assert result['completed_tasks'] == 0
        assert result['completion_rate'] == 0
        assert result['avg_hours'] == 0
        assert result['total_hours'] == 0
        
        print("   ✅ Возвращены нулевые значения для несуществующего сотрудника")

    def test_get_employee_performance_error(self):
        print("\n4. Тест обработки ошибки:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor

        mock_cursor.execute.side_effect = Exception("Database error")
        
        result = self.analytics.get_employee_performance(employee_id=1)
        
        assert result['employee_id'] == 1
        assert result['total_tasks'] == 0
        assert result['completed_tasks'] == 0
        
        print("   ✅ Ошибка обработана, возвращены нулевые значения")

    def test_get_project_burn_down_with_data(self):
        print("\n5. Тест get_project_burn_down с данными:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor

        mock_cursor.fetchone.return_value = (
            'Тестовый проект',  
            20,                 
            12,                 
            100.0,              
            80.0,               
            '2025-12-31',       
            500000.0,           
            '2025-01-01'        
        )
        
        result = self.analytics.get_project_burn_down(project_id=1)
        
        assert result['project_id'] == 1
        assert result['project_name'] == 'Тестовый проект'
        assert result['total_tasks'] == 20
        assert result['completed_tasks'] == 12
        assert result['completion_rate'] == 60.0
        assert result['estimated_hours'] == 100.0
        assert result['actual_hours'] == 80.0
        assert result['time_efficiency'] == 80.0
        assert result['remaining_tasks'] == 8
        assert result['actual_cost'] == 400000.0
        assert result['budget_usage'] == 80.0
        
        print("   ✅ Аналитика проекта рассчитана корректно")

    def test_get_project_burn_down_no_data(self):
        print("\n6. Тест get_project_burn_down без данных:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor
        
        mock_cursor.fetchone.return_value = None
        
        result = self.analytics.get_project_burn_down(project_id=999)
        
        assert result['project_id'] == 999
        assert result['project_name'] == 'Не найден'
        assert result['total_tasks'] == 0
        assert result['completed_tasks'] == 0
        
        print("   ✅ Проект не найден, возвращены нулевые значения")

    def test_get_project_burn_down_zero_values(self):
        print("\n7. Тест get_project_burn_down с нулевыми значениями:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor
        
        mock_cursor.fetchone.return_value = (
            'Пустой проект',
            0,      
            0,      
            0,      
            0,      
            None,   
            0,      
            None    
        )
        
        result = self.analytics.get_project_burn_down(project_id=1)
        
        assert result['completion_rate'] == 0
        assert result['time_efficiency'] == 0
        assert result['budget_usage'] == 0
        
        print("   ✅ Корректная обработка нулевых значений")

    def test_get_department_report_with_data(self):
        print("\n8. Тест get_department_report с данными:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor
        
        mock_cursor.fetchone.return_value = (
            3,      
            25,     
            15,     
            200.0,  
            180.0,  
            5,      
            10,     
            7,      
            3       
        )
        
        result = self.analytics.get_department_report(department='Разработка')
        
        assert result['department'] == 'Разработка'
        assert result['active_projects'] == 3
        assert result['total_tasks'] == 25
        assert result['completed_tasks'] == 15
        assert result['completion_rate'] == 60.0
        assert result['total_estimated_hours'] == 200.0
        assert result['total_actual_hours'] == 180.0
        assert result['total_workload'] == 180.0
        assert result['performance'] == 90.0
        assert result['priority_distribution']['low'] == 5
        assert result['priority_distribution']['medium'] == 10
        assert result['priority_distribution']['high'] == 7
        assert result['priority_distribution']['critical'] == 3
        
        print("   ✅ Отчет по отделу рассчитан корректно")

    def test_get_department_report_no_data(self):
        print("\n9. Тест get_department_report без данных:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor
        
        mock_cursor.fetchone.return_value = None
        
        result = self.analytics.get_department_report(department='НесуществующийОтдел')
        
        assert result['department'] == 'НесуществующийОтдел'
        assert result['active_projects'] == 0
        assert result['total_tasks'] == 0
        assert result['completed_tasks'] == 0
        assert result['priority_distribution']['low'] == 0
        assert result['priority_distribution']['medium'] == 0
        assert result['priority_distribution']['high'] == 0
        assert result['priority_distribution']['critical'] == 0
        
        print("   ✅ Отдел не найден, возвращены нулевые значения")

    def test_department_report_different_periods(self):
        print("\n10. Тест разных периодов:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor
        
        mock_cursor.fetchone.return_value = (1, 5, 3, 40.0, 35.0, 1, 2, 1, 1)
        
        periods = ['day', 'week', 'month', 'quarter', 'year']
        for period in periods:
            result = self.analytics.get_department_report(department='Разработка', period=period)
            assert result['period'] == period
        
        print("   ✅ Все периоды обработаны корректно")

    def test_completion_rate_zero_division(self):
        print("\n11. Тест деления на ноль:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor

        mock_cursor.fetchone.return_value = (0, 0, 0, 0, 0)
        
        result = self.analytics.get_employee_performance(employee_id=1)
        assert result['completion_rate'] == 0
        print("   ✅ Деление на ноль обработано (сотрудник)")

        mock_cursor.fetchone.return_value = ('Проект', 0, 0, 0, 0, None, 0, None)
        result = self.analytics.get_project_burn_down(project_id=1)
        assert result['completion_rate'] == 0
        print("   ✅ Деление на ноль обработано (проект)")

    def test_efficiency_calculation(self):
        print("\n12. Тест расчета эффективности:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor

        mock_cursor.fetchone.return_value = (5, 5, 4, 20, 25)
        result = self.analytics.get_employee_performance(employee_id=1)
        assert result['efficiency'] == 80.0
        print("   ✅ Эффективность 80% (факт < оценка)")

        mock_cursor.fetchone.return_value = (5, 5, 5, 25, 25)
        result = self.analytics.get_employee_performance(employee_id=2)
        assert result['efficiency'] == 100.0
        print("   ✅ Эффективность 100% (факт = оценка)")

        mock_cursor.fetchone.return_value = (5, 5, 6, 30, 25)
        result = self.analytics.get_employee_performance(employee_id=3)
        assert result['efficiency'] == 120.0
        print("   ✅ Эффективность 120% (факт > оценка)")

    def test_date_format(self):
        print("\n13. Тест формата дат:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor
        
        mock_cursor.fetchone.return_value = (5, 5, 5, 25, 25)
        
        result = self.analytics.get_employee_performance(
            employee_id=1,
            start_date='2024-01-01',
            end_date='2024-12-31'
        )
        assert result['period'] == '2024-01-01 - 2024-12-31'
        print("   ✅ Период отображается корректно")

    def test_rounding(self):
        print("\n14. Тест округления:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor

        mock_cursor.fetchone.return_value = (3, 1, 4.567, 13.789, 15.123)
        
        result = self.analytics.get_employee_performance(employee_id=1)
        
        assert result['avg_hours'] == 4.6
        assert result['total_hours'] == 13.8
        assert result['estimated_hours'] == 15.1
        assert result['completion_rate'] == 33.3
        
        print("   ✅ Числа округлены до 1 знака")

    def test_different_employee_ids(self):
        print("\n15. Тест разных ID:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor
        
        for emp_id in [1, 2, 3, 5, 10]:
            mock_cursor.fetchone.return_value = (5, 3, 4.5, 18.0, 20.0)
            result = self.analytics.get_employee_performance(employee_id=emp_id)
            
            assert result['employee_id'] == emp_id
        
        print("   ✅ Разные ID обрабатываются корректно")

    def test_different_project_ids(self):
        print("\n16. Тест разных ID проектов:")
        
        mock_cursor = MagicMock()
        self.mock_db_instance.cursor = mock_cursor
        
        for proj_id in [1, 2, 3, 4, 5]:
            mock_cursor.fetchone.return_value = (
                f'Проект {proj_id}',
                10, 5, 50.0, 40.0,
                '2025-12-31', 100000, '2025-01-01'
            )
            result = self.analytics.get_project_burn_down(project_id=proj_id)
            
            assert result['project_id'] == proj_id
        
        print("   ✅ Разные ID проектов обрабатываются корректно")

    def test_edge_values(self):
        print("\n17. Тест граничных значений:")
        
        with patch('app.analytics.Database') as mock_db_class:
            mock_db_instance = MagicMock()
            mock_db_class.return_value = mock_db_instance
            
            analytics = Analytics()

            mock_db_instance.cursor.fetchone.return_value = (
                1000000, 1000000, 1000, 10000000, 10000000
            )
            
            result = analytics.get_employee_performance(employee_id=1)
            assert result['total_tasks'] == 1000000
            assert result['avg_hours'] == 1000.0
            print("   ✅ Большие числа обработаны")
            
            analytics.close()