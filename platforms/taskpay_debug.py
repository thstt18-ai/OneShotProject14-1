
import asyncio
import logging
from pathlib import Path
from platforms.taskpay_http_client import TaskPayHTTPClient
from bs4 import BeautifulSoup
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def debug_taskpay():
    """Детальная диагностика TaskPay с анализом реальной структуры"""
    email = input("Email TaskPay: ")
    password = input("Password: ")
    
    async with TaskPayHTTPClient(email, password, force_real_mode=True) as client:
        # 1. Тест авторизации
        print("\n1️⃣ Тестируем авторизацию...")
        session = await client.login()
        if session:
            print(f"✅ Авторизация успешна! Balance: {session.get('balance', 0)}₽")
        else:
            print("❌ Ошибка авторизации")
            return
        
        # 2. Анализ структуры страниц
        print("\n2️⃣ Анализируем структуру TaskPay страниц...")
        
        urls_to_check = [
            'https://taskpay.ru/tasks',
            'https://taskpay.ru/lk',
            'https://taskpay.ru/dashboard',
        ]
        
        for url in urls_to_check:
            print(f"\n📄 Проверяем: {url}")
            try:
                structure = await client.debug_page_structure(url)
                
                print(f"   Title: {structure.get('title', 'N/A')}")
                print(f"   Links: {structure.get('links_count', 0)}")
                print(f"   Divs: {structure.get('divs_count', 0)}")
                print(f"   Tables: {structure.get('tables_count', 0)}")
                
                # Топ-10 классов
                from collections import Counter
                top_classes = Counter(structure.get('all_classes', [])).most_common(10)
                if top_classes:
                    print("\n   📊 Топ-10 классов:")
                    for cls, count in top_classes:
                        print(f"      - {cls}: {count}")
                
                # Сохраняем полную структуру
                debug_file = Path(f'/tmp/taskpay_{url.split("/")[-1]}.json')
                debug_file.write_text(json.dumps(structure, indent=2, ensure_ascii=False))
                print(f"   ✅ Структура сохранена: {debug_file}")
                
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
        
        # 3. Тест получения заданий
        print("\n3️⃣ Пробуем получить задания...")
        tasks = await client.get_available_tasks(limit=5)
        
        if tasks:
            print(f"✅ Найдено заданий: {len(tasks)}")
            for i, task in enumerate(tasks, 1):
                print(f"\n  {i}. {task.title}")
                print(f"     💰 {task.price}₽ | 📁 {task.category}")
                print(f"     🔗 {task.url}")
        else:
            print("❌ Задания не найдены")
            print("\n💡 Рекомендации:")
            print("   1. Проверьте файлы /tmp/taskpay_*.json")
            print("   2. Откройте /tmp/taskpay_structure.html в браузере")
            print("   3. Найдите реальные селекторы для задач")
            print("   4. Обновите код в taskpay_http_client.py")

if __name__ == '__main__':
    asyncio.run(debug_taskpay())
