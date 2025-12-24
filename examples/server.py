import socket
import threading
import json
from datetime import datetime

class MobileNetworkServer:
    def __init__(self, host='0.0.0.0', port=12345):
        self.host = host
        self.port = port
        self.server_socket = None
        self.clients = []
        self.running = False
        
    def start(self):
        """Запуск TCP сервера"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        
        print(f"Сервер запущен на {self.host}:{self.port}")
        print("Ожидание подключений...")
        
        self.running = True
        accept_thread = threading.Thread(target=self.accept_connections)
        accept_thread.daemon = True
        accept_thread.start()
        
        # Запускаем обработку команд в основном потоке
        self.command_loop()
    
    def accept_connections(self):
        """Принятие входящих подключений"""
        while self.running:
            try:
                client_socket, client_address = self.server_socket.accept()
                print(f"Новое подключение: {client_address}")
                
                # Создаем поток для обработки клиента
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, client_address)
                )
                client_thread.daemon = True
                client_thread.start()
                
                self.clients.append((client_socket, client_address))
                
            except Exception as e:
                if self.running:
                    print(f"Ошибка при принятии соединения: {e}")
    
    def handle_client(self, client_socket, client_address):
        """Обработка клиентского соединения"""
        try:
            while self.running:
                # Получаем данные от клиента
                data = client_socket.recv(4096)
                if not data:
                    break
                
                try:
                    # Пытаемся декодировать как JSON
                    message = json.loads(data.decode('utf-8'))
                    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Сообщение от {client_address}:")
                    print(f"Тип: {message.get('type', 'unknown')}")
                    
                    # Отправляем ответ в зависимости от типа сообщения
                    if message.get('type') == 'greeting':
                        response = {
                            'type': 'response',
                            'message': 'Hello from Python Server!',
                            'timestamp': datetime.now().isoformat(),
                            'protocol': 'TCP'
                        }
                        client_socket.send(json.dumps(response).encode('utf-8'))
                        
                    elif message.get('type') == 'network_info_request':
                        # Имитируем данные о сетях мобильной связи
                        network_data = {
                            'type': 'network_info',
                            'timestamp': datetime.now().isoformat(),
                            'networks': [
                                {
                                    'type': 'LTE',
                                    'mcc': '250',
                                    'mnc': '01',
                                    'cell_id': '176224801',
                                    'signal_strength': -85,
                                    'operator': 'MTS'
                                },
                                {
                                    'type': 'GSM',
                                    'mcc': '250',
                                    'mnc': '02',
                                    'cell_id': '4321',
                                    'signal_strength': -92,
                                    'operator': 'Megafon'
                                }
                            ]
                        }
                        client_socket.send(json.dumps(network_data).encode('utf-8'))
                        
                    else:
                        # Эхо-ответ
                        response = {
                            'type': 'echo',
                            'original_message': message,
                            'server_timestamp': datetime.now().isoformat()
                        }
                        client_socket.send(json.dumps(response).encode('utf-8'))
                        
                except json.JSONDecodeError:
                    # Если не JSON, обрабатываем как обычный текст
                    text_message = data.decode('utf-8', errors='ignore')
                    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Текстовое сообщение от {client_address}:")
                    print(f"Текст: {text_message}")
                    
                    # Отправляем ответ
                    response_text = f"Сервер получил: {text_message}"
                    client_socket.send(response_text.encode('utf-8'))
                    
        except ConnectionResetError:
            print(f"Клиент {client_address} отключился")
        except Exception as e:
            print(f"Ошибка при обработке клиента {client_address}: {e}")
        finally:
            client_socket.close()
            self.remove_client(client_socket)
    
    def remove_client(self, client_socket):
        """Удаление клиента из списка"""
        self.clients = [c for c in self.clients if c[0] != client_socket]
    
    def broadcast(self, message):
        """Отправка сообщения всем клиентам"""
        for client_socket, _ in self.clients:
            try:
                client_socket.send(message.encode('utf-8'))
            except:
                pass
    
    def command_loop(self):
        """Цикл обработки команд сервера"""
        while self.running:
            try:
                command = input("\nКоманда сервера (broadcast/status/quit): ").strip().lower()
                
                if command == 'quit':
                    self.stop()
                    break
                elif command == 'status':
                    print(f"Количество подключенных клиентов: {len(self.clients)}")
                elif command.startswith('broadcast '):
                    message = command[10:]
                    self.broadcast(f"BROADCAST: {message}")
                    print(f"Отправлено широковещательное сообщение: {message}")
                else:
                    print("Доступные команды:")
                    print("  broadcast <message> - отправить сообщение всем клиентам")
                    print("  status - показать статус сервера")
                    print("  quit - остановить сервер")
                    
            except KeyboardInterrupt:
                self.stop()
                break
    
    def stop(self):
        """Остановка сервера"""
        print("\nОстановка сервера...")
        self.running = False
        
        # Закрываем все клиентские соединения
        for client_socket, _ in self.clients:
            try:
                client_socket.close()
            except:
                pass
        
        # Закрываем серверный сокет
        if self.server_socket:
            self.server_socket.close()
        
        print("Сервер остановлен")

if __name__ == "__main__":
    server = MobileNetworkServer(port=12345)
    server.start()