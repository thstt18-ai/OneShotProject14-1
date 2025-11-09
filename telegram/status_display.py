"""
Status Display Manager - Отображение реального статуса работы бота
"""
import logging
from typing import Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class StatusDisplayManager:
    """Менеджер отображения реального статуса работы системы"""
    
    def __init__(self):
        self.status_cache = {}
        self.last_update = None
        self.orchestrator = None
        self.worker_manager = None
        
    def set_orchestrator(self, orchestrator):
        """Установка оркестратора для доступа к статусу"""
        self.orchestrator = orchestrator
        
    def set_worker_manager(self, worker_manager):
        """Установка менеджера воркеров"""
        self.worker_manager = worker_manager
    
    def get_real_status(self) -> Dict:
        """Получение реального статуса работы системы"""
        
        # Проверяем наличие оркестратора
        is_running = False
        is_paused = False
        
        if self.orchestrator:
            is_running = getattr(self.orchestrator, 'is_running', False)
            is_paused = getattr(self.orchestrator, 'is_paused', False)
        
        # Реальный статус из системы
        real_status = {
            'is_running': is_running,
            'is_paused': is_paused,
            'real_tasks_active': self._count_real_active_tasks(),
            'real_balance': self._get_real_balance(),
            'real_earnings_today': self._get_real_today_earnings(),
            'system_mode': self._get_real_system_mode(),
            'last_real_task_time': self._get_last_real_task_time(),
            'workers_count': self._get_workers_count(),
            'accounts_count': self._get_accounts_count()
        }
        
        self.status_cache = real_status
        self.last_update = datetime.now()
        
        return real_status
    
    def create_real_status_message(self) -> str:
        """Создание сообщения с реальным статусом"""
        
        status = self.get_real_status()
        
        if status['is_running'] and not status['is_paused']:
            status_text = f"""
🤖 <b>Статус: В РАБОТЕ</b>

📊 Реальные метрики:
• Активных задач: {status['real_tasks_active']}
• Баланс: {status['real_balance']:.2f}₽
• Заработок сегодня: {status['real_earnings_today']:.2f}₽
• Последняя задача: {status['last_real_task_time']}

👥 Система:
• Воркеров: {status['workers_count']}
• Аккаунтов: {status['accounts_count']}
• Режим: {status['system_mode']}

✅ Система работает в реальном режиме
            """
        elif status['is_paused']:
            status_text = f"""
⏸️ <b>Статус: НА ПАУЗЕ</b>

📊 Приостановлено:
• Баланс: {status['real_balance']:.2f}₽
• Заработок сегодня: {status['real_earnings_today']:.2f}₽

👥 Система:
• Воркеров: {status['workers_count']}
• Аккаунтов: {status['accounts_count']}

▶️ Нажмите "Запустить" для продолжения
            """
        else:
            status_text = f"""
🛑 <b>Статус: ОСТАНОВЛЕН</b>

📊 Система готова:
• Баланс: {status['real_balance']:.2f}₽
• Заработок сегодня: {status['real_earnings_today']:.2f}₽

👥 Ресурсы:
• Воркеров готово: {status['workers_count']}
• Аккаунтов: {status['accounts_count']}
• Режим: {status['system_mode']}

🚀 Нажмите "Запустить" для начала работы
            """
        
        return status_text.strip()
    
    def _check_if_system_running(self) -> bool:
        """Проверка, запущена ли система"""
        if self.orchestrator:
            return getattr(self.orchestrator, 'is_running', False)
        return False
    
    def _check_if_system_paused(self) -> bool:
        """Проверка, на паузе ли система"""
        if self.orchestrator:
            return getattr(self.orchestrator, 'is_paused', False)
        return False
    
    def _count_real_active_tasks(self) -> int:
        """Подсчет реальных активных задач"""
        try:
            if self.orchestrator and hasattr(self.orchestrator, 'task_queue'):
                return len(self.orchestrator.task_queue)
            elif self.worker_manager and hasattr(self.worker_manager, 'task_queue'):
                return len(self.worker_manager.task_queue)
            return 0
        except:
            return 0
    
    def _get_real_balance(self) -> float:
        """Получение реального баланса"""
        try:
            if self.orchestrator and hasattr(self.orchestrator, 'total_balance'):
                return float(self.orchestrator.total_balance)
            elif self.worker_manager and hasattr(self.worker_manager, 'total_balance'):
                return float(self.worker_manager.total_balance)
            return 0.0
        except:
            return 0.0
    
    def _get_real_today_earnings(self) -> float:
        """Получение реального заработка за сегодня"""
        try:
            if self.orchestrator and hasattr(self.orchestrator, 'earned_today'):
                return float(self.orchestrator.earned_today)
            elif self.worker_manager and hasattr(self.worker_manager, 'earned_today'):
                return float(self.worker_manager.earned_today)
            return 0.0
        except:
            return 0.0
    
    def _get_real_system_mode(self) -> str:
        """Получение реального режима системы"""
        try:
            import os
            demo_mode = os.getenv('DEMO_MODE', 'false').lower() == 'true'
            
            if demo_mode:
                return 'DEMO'
            else:
                return 'REAL'
        except:
            return 'UNKNOWN'
    
    def _get_last_real_task_time(self) -> str:
        """Получение времени последней реальной задачи"""
        try:
            if self.orchestrator and hasattr(self.orchestrator, 'last_task_time'):
                last_time = self.orchestrator.last_task_time
                if last_time:
                    return last_time.strftime('%H:%M:%S')
            return 'нет данных'
        except:
            return 'нет данных'
    
    def _get_workers_count(self) -> int:
        """Получение количества воркеров"""
        try:
            if self.worker_manager and hasattr(self.worker_manager, 'workers'):
                return len(self.worker_manager.workers)
            return 0
        except:
            return 0
    
    def _get_accounts_count(self) -> int:
        """Получение количества аккаунтов"""
        try:
            if self.worker_manager and hasattr(self.worker_manager, 'accounts'):
                return len(self.worker_manager.accounts)
            elif self.orchestrator and hasattr(self.orchestrator, 'accounts'):
                return len(self.orchestrator.accounts)
            return 0
        except:
            return 0
    
    def create_short_status(self) -> str:
        """Создание короткого статуса для инлайн-кнопок"""
        status = self.get_real_status()
        
        if status['is_running']:
            return f"🟢 Работает | {status['real_earnings_today']:.2f}₽"
        elif status['is_paused']:
            return f"🟡 Пауза | {status['real_balance']:.2f}₽"
        else:
            return f"🔴 Остановлен | {status['real_balance']:.2f}₽"
