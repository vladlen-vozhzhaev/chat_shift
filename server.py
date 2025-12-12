import hashlib
import socket
import threading
import mysql.connector

def connect_db():
    return mysql.connector.connect(
        host="127.127.126.25",
        user="root",
        password="",
        database="chat_shift"
    )

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    conn = connect_db()
    cursor = conn.cursor()
    try:
        hashed_password = hash_password(password)
        cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, hashed_password))
        conn.commit()
        return True
    except mysql.connector.Error as err:
        print(f"Ошибка регистрации {err}")
        return False
    finally:
        cursor.close()
        conn.close()


def auth_user(username, password): # username = " admin'# "
    conn = connect_db()
    cursor = conn.cursor()
    try:
        hashed_password = hash_password(password)
        cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, hashed_password))
        user = cursor.fetchone()
        return user is not None
    except mysql.connector.Error as err:
        print(f"Ошибка авторизации: {err}")
        return False
    finally:
        cursor.close()
        conn.close()


def main():
    client_sockets = []
    lock = threading.Lock()
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind(('localhost', 9123))
        server_socket.listen(5)

        print("Сервер запущен")
        while True:
            client_socket, address = server_socket.accept()
            print(f"Клиент подключился {address}")

            with lock:
                client_sockets.append(client_socket)

            def handle_client(client_socket):
                try:
                    menu =  "1. Регистрация\n2.Авторизация\nВыберите действие (1/2):"
                    client_socket.send(menu.encode("utf-8"))
                    choice = client_socket.recv(1024).decode("utf-8").strip()

                    if choice == "1":
                        client_socket.send("Enter username: ".encode("utf-8"))
                        username = client_socket.recv(1024).decode("utf-8").strip()
                        client_socket.send("Enter password: ".encode("utf-8"))
                        password = client_socket.recv(1024).decode("utf-8").strip()

                        if register_user(username, password):
                            client_socket.send("Регистрация успешна!".encode("utf-8"))
                            if auth_user(username, password):
                                client_socket.send("Авторизация успешна!".encode("utf-8"))
                            else:
                                client_socket.send("Ошибка авторизации".encode("utf-8"))
                                return
                        else:
                            client_socket.send("Ошибка регистрации".encode("utf-8"))
                    elif choice == "2":
                        client_socket.send("Enter username: ".encode("utf-8"))
                        username = client_socket.recv(1024).decode("utf-8").strip()
                        client_socket.send("Enter password: ".encode("utf-8"))
                        password = client_socket.recv(1024).decode("utf-8").strip()
                        if auth_user(username, password):
                            client_socket.send("Авторизация успешна!".encode("utf-8"))
                        else:
                            client_socket.send("Ошибка авторизации".encode("utf-8"))
                            return
                    else:
                        client_socket.send("Неверный выбор".encode("utf-8"))
                        return

                    print(f"Пользователь {username} авторизован")
                    while True:
                        request = client_socket.recv(1024).decode("utf-8")
                        print(username+": "+request)
                        with lock:
                            for sock in client_sockets:
                                if sock != client_socket:
                                    try:
                                        msg = username+": "+request
                                        sock.send(msg.encode("utf-8"))
                                    except:
                                        client_sockets.remove(sock)

                except:
                    print("Клиент отключился")
                    with lock:
                        if client_socket in client_sockets:
                            client_sockets.remove(client_socket)
                    client_socket.close()

            thread = threading.Thread(target=handle_client, args=(client_socket,))
            thread.daemon = True
            thread.start()
    except OSError:
        print("Порт 9123 занят")

main()