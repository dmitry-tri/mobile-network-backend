
### **server/test_client.py** - Тестовый клиент для проверки сервера:

```python
#!/usr/bin/env python3
"""
Тестовый клиент для проверки ZMQ сервера
"""

import zmq
import time
import sys

def test_connection(server_ip="127.0.0.1", server_port=5556):
    """Тестирование подключения к серверу"""
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    
    try:
        # Подключаемся к серверу
        socket.connect(f"tcp://{server_ip}:{server_port}")
        socket.setsockopt(zmq.RCVTIMEO, 5000)  # Таймаут 5 секунд
        
        print(f"Подключение к {server_ip}:{server_port}...")
        
        # Отправляем тестовое сообщение
        test_message = "Test message from Python client"
        print(f"Отправка: {test_message}")
        socket.send_string(test_message)
        
        # Получаем ответ
        response = socket.recv_string()
        print(f"Ответ сервера: {response}")
        
        return True
        
    except zmq.ZMQError as e:
        print(f"Ошибка ZMQ: {e}")
        return False
    except Exception as e:
        print(f"Ошибка: {e}")
        return False
    finally:
        socket.close()
        context.term()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        server_ip = sys.argv[1]
    else:
        server_ip = "127.0.0.1"
    
    if len(sys.argv) > 2:
        server_port = int(sys.argv[2])
    else:
        server_port = 5556
    
    test_connection(server_ip, server_port)