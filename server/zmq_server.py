#!/usr/bin/env python3
"""
ZMQ сервер для приема сообщений от Android клиента
"""

import zmq
import json
import time
import threading
from datetime import datetime
from pathlib import Path

class ZmqAndroidServer:
    def __init__(self, host="0.0.0.0", port=5556, data_file="android_messages.json"):
        self.host = host
        self.port = port
        self.data_file = data_file
        self.running = False
        self.message_count = 0
        self.server_thread = None
        
        # Создаем директорию для данных если нет
        Path("data").mkdir(exist_ok=True)
        self.data_path = Path("data") / data_file
        
        # Загружаем предыдущие сообщения
        self.load_messages()
    
    def load_messages(self):
        """Загрузка сохраненных сообщений"""
        try:
            if self.data_path.exists():
                with open(self.data_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.message_count = data.get('total_messages', 0)
                    print(f"Загружено {self.message_count} сообщений из файла")
            else:
                # Создаем файл с начальными данными
                initial_data = {
                    'total_messages': 0,
                    'messages': [],
                    'created_at': datetime.now().isoformat()
                }
                with open(self.data_path, 'w', encoding='utf-8') as f:
                    json.dump(initial_data, f, ensure_ascii=False, indent=2)
                print(f"Создан новый файл данных: {self.data_path}")
                
        except Exception as e:
            print(f"Ошибка загрузки данных: {e}")
            self.message_count = 0
    
    def save_message(self, message):
        """Сохранение сообщения в файл"""
        try:
            # Загружаем текущие данные
            if self.data_path.exists():
                with open(self.data_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            else:
                data = {
                    'total_messages': 0,
                    'messages': [],
                    'created_at': datetime.now().isoformat()
                }
            
            # Добавляем новое сообщение
            message_data = {
                'id': self.message_count + 1,
                'message': message,
                'timestamp': datetime.now().isoformat(),
                'source': 'android',
                'received_at': time.time()
            }
            
            data['messages'].append(message_data)
            data['total_messages'] = len(data['messages'])
            data['updated_at'] = datetime.now().isoformat()
            
            # Сохраняем обратно
            with open(self.data_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            self.message_count = data['total_messages']
            print(f"Сообщение сохранено. Всего: {self.message_count}")
            return True
            
        except Exception as e:
            print(f"Ошибка сохранения сообщения: {e}")
            return False
    
    def print_statistics(self):
        """Вывод статистики"""
        try:
            if self.data_path.exists():
                with open(self.data_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                print("\n" + "="*50)
                print("СТАТИСТИКА СЕРВЕРА")
                print("="*50)
                print(f"Всего сообщений: {data['total_messages']}")
                print(f"Создан: {data.get('created_at', 'N/A')}")
                print(f"Обновлен: {data.get('updated_at', 'N/A')}")
                
                if data['messages']:
                    print("\nПоследние 5 сообщений:")
                    for msg in data['messages'][-5:]:
                        print(f"  [{msg['timestamp']}] #{msg['id']}: {msg['message']}")
                print("="*50 + "\n")
                
        except Exception as e:
            print(f"Ошибка вывода статистики: {e}")
    
    def start_server(self):
        """Запуск ZMQ сервера"""
        context = zmq.Context()
        socket = context.socket(zmq.REP)
        
        try:
            bind_address = f"tcp://{self.host}:{self.port}"
            socket.bind(bind_address)
            
            print(f"ZMQ сервер запущен на {bind_address}")
            print("Ожидание сообщений от Android клиента...")
            print("Нажмите Ctrl+C для остановки\n")
            
            self.running = True
            
            while self.running:
                try:
                    # Получаем сообщение от клиента
                    message_bytes = socket.recv_string()
                    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Получено сообщение:")
                    print(f"  Содержимое: {message_bytes}")
                    
                    # Сохраняем сообщение
                    if self.save_message(message_bytes):
                        print(f"  Сохранено в файл: {self.data_path}")
                    
                    # Отправляем ответ клиенту
                    response = f"Hello from Server! Received: {self.message_count}"
                    socket.send_string(response)
                    print(f"  Отправлен ответ: {response}")
                    
                    # Периодически выводим статистику
                    if self.message_count % 5 == 0:
                        self.print_statistics()
                        
                except zmq.ZMQError as e:
                    if self.running:
                        print(f"Ошибка ZMQ: {e}")
                        break
                except KeyboardInterrupt:
                    print("\nПолучен сигнал прерывания")
                    break
                except Exception as e:
                    print(f"Неожиданная ошибка: {e}")
                    break
                    
        except Exception as e:
            print(f"Ошибка запуска сервера: {e}")
        finally:
            self.running = False
            socket.close()
            context.term()
            print("\nСервер остановлен")
    
    def start_in_thread(self):
        """Запуск сервера в отдельном потоке"""
        if not self.running:
            self.server_thread = threading.Thread(target=self.start_server, daemon=True)
            self.server_thread.start()
            time.sleep(1)  # Даем время на запуск
            return True
        return False
    
    def stop(self):
        """Остановка сервера"""
        self.running = False
        if self.server_thread:
            self.server_thread.join(timeout=2)
        print("Сервер остановлен")

def show_help():
    """Показать справку по командам"""
    print("\nДоступные команды:")
    print("  start    - Запустить сервер")
    print("  stop     - Остановить сервер")
    print("  stats    - Показать статистику")
    print("  clear    - Очистить данные")
    print("  help     - Показать эту справку")
    print("  exit     - Выйти из программы")

def clear_data():
    """Очистка данных"""
    try:
        data_file = Path("data/android_messages.json")
        if data_file.exists():
            data_file.unlink()
            print("Данные очищены")
        else:
            print("Файл данных не найден")
    except Exception as e:
        print(f"Ошибка очистки данных: {e}")

def main():
    """Основная функция"""
    print("="*60)
    print("ZMQ СЕРВЕР ДЛЯ ПРИЕМА СООБЩЕНИЙ ОТ ANDROID")
    print("="*60)
    
    server = ZmqAndroidServer(port=5556)
    
    show_help()
    
    while True:
        try:
            command = input("\nВведите команду: ").strip().lower()
            
            if command == 'start':
                if not server.running:
                    server.start_in_thread()
                else:
                    print("Сервер уже запущен")
                    
            elif command == 'stop':
                server.stop()
                
            elif command == 'stats':
                server.print_statistics()
                
            elif command == 'clear':
                if not server.running:
                    clear_data()
                    server.load_messages()  # Перезагружаем данные
                else:
                    print("Остановите сервер перед очисткой данных")
                    
            elif command == 'help':
                show_help()
                
            elif command == 'exit':
                server.stop()
                print("Выход из программы")
                break
                
            else:
                print("Неизвестная команда. Введите 'help' для списка команд")
                
        except KeyboardInterrupt:
            print("\nПолучен сигнал прерывания")
            server.stop()
            break
        except Exception as e:
            print(f"Ошибка: {e}")

if __name__ == "__main__":
    main()