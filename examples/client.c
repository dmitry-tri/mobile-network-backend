#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>
#include <netdb.h>
#include <time.h>

#define BUFFER_SIZE 4096
#define SERVER_PORT 12345

// Структура для хранения информации о сетях
typedef struct {
    char type[10];
    char mcc[5];
    char mnc[5];
    char cell_id[20];
    int signal_strength;
    char operator_name[50];
} NetworkInfo;

void print_network_info(const char *json_response) {
    printf("\n=== Информация о сетях мобильной связи ===\n");
    
    // Простой парсинг JSON (для демонстрации)
    // В реальном приложении лучше использовать библиотеку для JSON
    char *token = strtok((char *)json_response, "{}\":,");
    while (token != NULL) {
        if (strstr(token, "LTE") || strstr(token, "GSM") || strstr(token, "5G")) {
            printf("Тип сети: %s\n", token);
        } else if (strstr(token, "mcc")) {
            printf("MCC: %s\n", token + 5);
        } else if (strstr(token, "mnc")) {
            printf("MNC: %s\n", token + 5);
        } else if (strstr(token, "cell_id")) {
            printf("Cell ID: %s\n", token + 9);
        } else if (strstr(token, "signal_strength")) {
            printf("Сигнал: %s dBm\n", token + 17);
        } else if (strstr(token, "operator")) {
            printf("Оператор: %s\n", token + 11);
        }
        token = strtok(NULL, "{}\":,");
    }
    printf("=========================================\n");
}

int main(int argc, char *argv[]) {
    int sock = 0;
    struct sockaddr_in serv_addr;
    char buffer[BUFFER_SIZE] = {0};
    char server_ip[20] = "127.0.0.1"; // По умолчанию localhost
    
    // Парсинг аргументов командной строки
    if (argc > 1) {
        strncpy(server_ip, argv[1], sizeof(server_ip) - 1);
    }
    
    printf("C TCP Клиент - Подключение к %s:%d\n", server_ip, SERVER_PORT);
    
    // Создание сокета
    if ((sock = socket(AF_INET, SOCK_STREAM, 0)) < 0) {
        printf("\nОшибка создания сокета\n");
        return -1;
    }
    
    serv_addr.sin_family = AF_INET;
    serv_addr.sin_port = htons(SERVER_PORT);
    
    // Преобразование IP адреса из текста в бинарный формат
    if (inet_pton(AF_INET, server_ip, &serv_addr.sin_addr) <= 0) {
        printf("\nНеверный адрес/ Адрес не поддерживается\n");
        return -1;
    }
    
    // Подключение к серверу
    if (connect(sock, (struct sockaddr *)&serv_addr, sizeof(serv_addr)) < 0) {
        printf("\nОшибка подключения\n");
        return -1;
    }
    
    printf("Успешно подключено к серверу!\n\n");
    
    int choice;
    while (1) {
        printf("Выберите действие:\n");
        printf("1. Отправить приветствие\n");
        printf("2. Запросить информацию о сетях\n");
        printf("3. Отправить текстовое сообщение\n");
        printf("4. Выйти\n");
        printf("Выбор: ");
        scanf("%d", &choice);
        getchar(); // Очистка буфера
        
        switch (choice) {
            case 1: {
                // Отправка JSON приветствия
                const char *greeting = "{\"type\": \"greeting\", \"message\": \"Hello from C Client!\", \"client\": \"c\", \"timestamp\": ";
                char timestamp[20];
                sprintf(timestamp, "%ld", time(NULL));
                
                char message[BUFFER_SIZE];
                snprintf(message, sizeof(message), "%s%s}", greeting, timestamp);
                
                send(sock, message, strlen(message), 0);
                printf("Отправлено приветствие\n");
                
                // Получение ответа
                memset(buffer, 0, BUFFER_SIZE);
                int bytes_received = recv(sock, buffer, BUFFER_SIZE - 1, 0);
                if (bytes_received > 0) {
                    printf("Ответ от сервера: %s\n", buffer);
                }
                break;
            }
            
            case 2: {
                // Запрос информации о сетях
                const char *network_request = "{\"type\": \"network_info_request\", \"client\": \"c_client\", \"request_id\": 12345}";
                
                send(sock, network_request, strlen(network_request), 0);
                printf("Запрос информации о сетях отправлен\n");
                
                // Получение ответа
                memset(buffer, 0, BUFFER_SIZE);
                int bytes_received = recv(sock, buffer, BUFFER_SIZE - 1, 0);
                if (bytes_received > 0) {
                    print_network_info(buffer);
                }
                break;
            }
            
            case 3: {
                // Отправка текстового сообщения
                char text_message[256];
                printf("Введите сообщение: ");
                fgets(text_message, sizeof(text_message), stdin);
                text_message[strcspn(text_message, "\n")] = 0; // Удаление \n
                
                send(sock, text_message, strlen(text_message), 0);
                printf("Текстовое сообщение отправлено\n");
                
                // Получение ответа
                memset(buffer, 0, BUFFER_SIZE);
                int bytes_received = recv(sock, buffer, BUFFER_SIZE - 1, 0);
                if (bytes_received > 0) {
                    printf("Ответ от сервера: %s\n", buffer);
                }
                break;
            }
            
            case 4:
                printf("Завершение работы...\n");
                close(sock);
                return 0;
                
            default:
                printf("Неверный выбор\n");
        }
        
        printf("\n");
    }
    
    close(sock);
    return 0;
}