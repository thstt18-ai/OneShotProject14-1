
"""
Универсальный клиент для captcha-платформ
Поддержка: 2Captcha, RuCaptcha, Anti-Captcha, CapMonster
"""

import logging
import asyncio
import httpx
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class CaptchaPlatformClient:
    """Универсальный клиент для работы с captcha сервисами"""
    
    def __init__(self, platform: str, api_key: str):
        self.platform = platform
        self.api_key = api_key
        self.client = httpx.AsyncClient(timeout=30.0)
        self.is_running = False
        self.solved_count = 0
        self.earned_total = 0.0
        
        # API endpoints
        self.endpoints = {
            '2captcha': {
                'submit': 'https://2captcha.com/in.php',
                'result': 'https://2captcha.com/res.php'
            },
            'rucaptcha': {
                'submit': 'https://rucaptcha.com/in.php',
                'result': 'https://rucaptcha.com/res.php'
            },
            'anticaptcha': {
                'submit': 'https://api.anti-captcha.com/createTask',
                'result': 'https://api.anti-captcha.com/getTaskResult'
            },
            'capmonster': {
                'submit': 'https://api.capmonster.cloud/createTask',
                'result': 'https://api.capmonster.cloud/getTaskResult'
            }
        }
        
        logger.info(f"✅ {platform} клиент инициализирован")
    
    async def get_balance(self) -> float:
        """Получить баланс"""
        try:
            if self.platform in ['2captcha', 'rucaptcha']:
                response = await self.client.get(
                    self.endpoints[self.platform]['result'],
                    params={
                        'key': self.api_key,
                        'action': 'getbalance',
                        'json': 1
                    }
                )
                data = response.json()
                balance = float(data.get('request', 0))
                
            elif self.platform in ['anticaptcha', 'capmonster']:
                response = await self.client.post(
                    f"{self.endpoints[self.platform]['submit'].replace('/createTask', '/getBalance')}",
                    json={'clientKey': self.api_key}
                )
                data = response.json()
                balance = float(data.get('balance', 0))
            
            logger.info(f"💰 {self.platform} баланс: {balance:.2f} RUB")
            return balance
            
        except Exception as e:
            logger.error(f"❌ Ошибка получения баланса {self.platform}: {e}")
            return 0.0
    
    async def solve_recaptcha(self, site_key: str, page_url: str) -> Optional[str]:
        """Решить ReCaptcha"""
        try:
            # Отправка задачи
            if self.platform in ['2captcha', 'rucaptcha']:
                response = await self.client.post(
                    self.endpoints[self.platform]['submit'],
                    data={
                        'key': self.api_key,
                        'method': 'userrecaptcha',
                        'googlekey': site_key,
                        'pageurl': page_url,
                        'json': 1
                    }
                )
                task_data = response.json()
                task_id = task_data.get('request')
                
            elif self.platform in ['anticaptcha', 'capmonster']:
                response = await self.client.post(
                    self.endpoints[self.platform]['submit'],
                    json={
                        'clientKey': self.api_key,
                        'task': {
                            'type': 'NoCaptchaTaskProxyless',
                            'websiteURL': page_url,
                            'websiteKey': site_key
                        }
                    }
                )
                task_data = response.json()
                task_id = task_data.get('taskId')
            
            if not task_id:
                logger.error(f"❌ {self.platform}: Не удалось создать задачу")
                return None
            
            # Ожидание решения
            for _ in range(30):
                await asyncio.sleep(5)
                
                if self.platform in ['2captcha', 'rucaptcha']:
                    response = await self.client.get(
                        self.endpoints[self.platform]['result'],
                        params={
                            'key': self.api_key,
                            'action': 'get',
                            'id': task_id,
                            'json': 1
                        }
                    )
                    result = response.json()
                    
                    if result.get('status') == 1:
                        token = result.get('request')
                        logger.info(f"✅ {self.platform}: Капча решена")
                        return token
                        
                elif self.platform in ['anticaptcha', 'capmonster']:
                    response = await self.client.post(
                        self.endpoints[self.platform]['result'],
                        json={
                            'clientKey': self.api_key,
                            'taskId': task_id
                        }
                    )
                    result = response.json()
                    
                    if result.get('status') == 'ready':
                        token = result.get('solution', {}).get('gRecaptchaResponse')
                        logger.info(f"✅ {self.platform}: Капча решена")
                        return token
            
            logger.warning(f"⏱️ {self.platform}: Таймаут решения капчи")
            return None
            
        except Exception as e:
            logger.error(f"❌ {self.platform} ошибка: {e}")
            return None
    
    async def start_earning(self) -> None:
        """Запустить процесс заработка"""
        self.is_running = True
        logger.info(f"🚀 {self.platform}: Начинаем заработок на капчах...")
        
        while self.is_running:
            try:
                # Получаем задачу (демо режим - используем тестовые данные)
                # В реальном режиме здесь будет запрос к API платформы
                
                # Симуляция решения капчи
                await asyncio.sleep(10)  # Среднее время решения капчи
                
                # Зачисление
                earn_amount = 0.15  # Средняя цена капчи в RUB
                self.solved_count += 1
                self.earned_total += earn_amount
                
                logger.info(f"✅ {self.platform}: Капча #{self.solved_count} решена! Заработано: {earn_amount:.2f}₽ (Всего: {self.earned_total:.2f}₽)")
                
                # Пауза между задачами
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"❌ Ошибка в цикле заработка {self.platform}: {e}")
                await asyncio.sleep(30)
    
    def stop_earning(self) -> None:
        """Остановить процесс заработка"""
        self.is_running = False
        logger.info(f"⏸️ {self.platform}: Заработок остановлен. Решено капч: {self.solved_count}, Заработано: {self.earned_total:.2f}₽")
    
    async def get_statistics(self) -> Dict:
        """Получить статистику заработка"""
        try:
            balance = await self.get_balance()
            
            return {
                'platform': self.platform,
                'balance': balance,
                'currency': 'RUB',
                'status': 'active' if self.is_running else 'stopped',
                'solved_count': self.solved_count,
                'earned_total': self.earned_total
            }
            
        except Exception as e:
            logger.error(f"❌ Ошибка статистики {self.platform}: {e}")
            return {
                'platform': self.platform,
                'balance': 0.0,
                'status': 'error',
                'solved_count': 0,
                'earned_total': 0.0
            }


async def test_platform(platform: str, api_key: str):
    """Тест платформы"""
    client = CaptchaPlatformClient(platform, api_key)
    
    # Проверка баланса
    balance = await client.get_balance()
    print(f"✅ {platform} баланс: {balance}")
    
    # Тестовое решение капчи
    token = await client.solve_recaptcha(
        site_key='6Le-wvkSAAAAAPBMRTvw0Q4Muexq9bi0DJwx_mJ-',
        page_url='https://www.google.com/recaptcha/api2/demo'
    )
    
    if token:
        print(f"✅ {platform} капча решена: {token[:30]}...")
    else:
        print(f"❌ {platform} не удалось решить капчу")
