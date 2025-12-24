import socket
import json
import threading
import time

class MobileNetworkClient:
    def __init__(self, host='127.0.0.1', port=12345):
        self.host = host
        self.port = port
        self.client_socket = None
        self.running = False
    
    def connect(self):
        """Подключение к серверу"""
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            self.running = True
            
            print(f"Подключено к серверу {self.host}:{self.port}")
            
            # Запускаем поток для приема сообщений
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
            return True
            
        except Exception as e:
            print(f"Ошибка подключения: {e}")
            return False
    
    def receive_messages(self):
        """Прием сообщений от сервера"""
        while self.running:
            try:
                data = self.client_socket.recv(4096)
                if not data:
                    print("Соединение с сервером разорвано")
                    self.running = False
                    break
                
                try:
                    # Пытаемся декодировать как JSON
                    message = json.loads(data.decode('utf-8'))
                    print(f"\n[СЕРВЕР] Получено JSON сообщение:")
                    print(json.dumps(message, indent=2, ensure_ascii=False))
                except json.JSONDecodeError:
                    # Если не JSON, выводим как текст
                    text_message = data.decode('utf-8', errors='ignore')
                    print(f"\n[СЕРВЕР] Получено текстовое сообщение: {text_message}")
                    
            except ConnectionResetError:
                print("Соединение с сервером разорвано")
                self.running = False
                break
            except Exception as e:
                if self.running:
                    print(f"Ошибка при приеме сообщения: {e}")
    
    def send_message(self, message_type="greeting", custom_message=None):
        """Отправка сообщения на сервер"""
        if not self.running or not self.client_socket:
            print("Не подключено к серверу")
            return
        
        if message_type == "greeting":
            message = {
                'type': 'greeting',
                'message': 'Hello from Python Client!',
                'client_type': 'python',
                'timestamp': time.time()
            }
        elif message_type == "network_info_request":
            message = {
                'type': 'network_info_request',
                'request_id': int(time.time()),
                'client': 'python_client'
            }
        elif message_type == "custom" and custom_message:
            message = custom_message
        else:
            message = {'type': 'message', 'content': message_type}
        
        try:
            json_message = json.dumps(message)
            self.client_socket.send(json_message.encode('utf-8'))
            print(f"\n[КЛИЕНТ] Отправлено сообщение типа: {message.get('type', 'unknown')}")
            return True
        except Exception as e:
            print(f"Ошибка отправки: {e}")
            return False
    
    def send_text(self, text):
        """Отправка текстового сообщения"""
        if not self.running or not self.client_socket:
            print("Не подключено к серверу")
            return
        
        try:
            self.client_socket.send(text.encode('utf-8'))
            print(f"\n[КЛИЕНТ] Отправлен текст: {text}")
            return True
        except Exception as e:
            print(f"Ошибка отправки текста: {e}")
            return False
    
    def disconnect(self):
        """Отключение от сервера"""
        self.running = False
        if self.client_socket:
            self.client_socket.close()
        print("Отключено от сервера")
    
    def interactive_mode(self):
        """Интерактивный режим работы клиента"""
        print("\n=== Python TCP Клиент ===")
        print("Команды:")
        print("  1. greeting - отправить приветствие")
        print("  2. network - запросить информацию о сетях")
        print("  3. text <сообщение> - отправить текстовое сообщение")
        print("  4. json <json-строка> - отправить JSON сообщение")
        print("  5. status - показать статус подключения")
        print("  6. quit - выход")
        
        while self.running:
            try:
                command = input("\nКоманда: ").strip()
                
                if command == 'quit':
                    break
                elif command == '1' or command == 'greeting':
                    self.send_message("greeting")
                elif command == '2' or command == 'network':
                    self.send_message("network_info_request")
                elif command.startswith('text '):
                    text = command[5:]
                    self.send_text(text)
                elif command.startswith('json '):
                    json_str = command[5:]
                    try:
                        custom_message = json.loads(json_str)
                        self.send_message("custom", custom_message)
                    except json.JSONDecodeError:
                        print("Ошибка: неверный JSON формат")
                elif command == 'status':
                    print(f"Статус: {'подключен' if self.running else 'отключен'}")
                else:
                    print("Неизвестная команда")
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Ошибка: {e}")

if __name__ == "__main__":
    # Настройки подключения
    SERVER_HOST = '127.0.0.1'  # Для тестирования на одном компьютере
    # SERVER_HOST = '10.0.2.2'  # Для подключения с Android эмулятора
    # SERVER_HOST = '192.168.1.100'  # Для подключения с реального устройства
    
    client = MobileNetworkClient(SERVER_HOST, 12345)
    
    if client.connect():
        client.interactive_mode()
    
    client.disconnect()