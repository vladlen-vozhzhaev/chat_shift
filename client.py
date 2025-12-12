import socket
import sys
import threading


def main():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect(('127.0.0.1', 9123))
    print("Подключились к серверу")

    def receive_message():
        try:
            while True:
                response = client_socket.recv(1024).decode("utf-8")
                print(response)
        except:
            print("Потеряно соединение с сервером")
        sys.exit()

    thread = threading.Thread(target=receive_message)
    thread.daemon = True
    thread.start()

    while True:
        try:
            print("Введите сообщение: ")
            msg = input()
            client_socket.send(msg.encode("utf-8"))
        except:
            print("Потеряно соединение с сервером")

if __name__ == '__main__':
    main()