import socket
import threading
from datetime import datetime

HOST = "0.0.0.0"
PORT = 9999

clients = []
usernames = []

lock = threading.Lock()

def log(message):
    time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("chat.log", "a") as f:
        f.write(f"[{time}] {message}\n")

def broadcast(message, sender=None):
    for client in clients:
        if client != sender:
            try:
                client.send(message.encode())
            except:
                remove_client(client)

def remove_client(client):
    if client in clients:
        index = clients.index(client)
        username = usernames[index]

        clients.remove(client)
        usernames.remove(username)

        broadcast(f"🔴 {username} left the chat")
        log(f"{username} disconnected")

        client.close()

def handle_client(client):
    while True:
        try:
            message = client.recv(1024).decode().strip()

            if not message:
                break

            index = clients.index(client)
            username = usernames[index]

            # COMMANDS
            if message == "/help":
                help_text = (
                    "Commands:\n"
                    "/list - show users\n"
                    "/msg username message - private message\n"
                    "/name newname - change username\n"
                    "/quit - exit\n"
                )
                client.send(help_text.encode())
                continue

            if message == "/list":
                client.send(f"Online: {', '.join(usernames)}".encode())
                continue

            if message.startswith("/msg"):
                parts = message.split(" ", 2)
                if len(parts) < 3:
                    client.send("Usage: /msg username message".encode())
                    continue

                target, msg = parts[1], parts[2]

                if target in usernames:
                    target_index = usernames.index(target)
                    target_client = clients[target_index]
                    target_client.send(f"(Private) {username}: {msg}".encode())
                else:
                    client.send("User not found".encode())
                continue

            if message.startswith("/name"):
                parts = message.split(" ", 1)
                if len(parts) < 2:
                    client.send("Usage: /name newname".encode())
                    continue

                new_name = parts[1]

                if new_name in usernames:
                    client.send("Name already taken".encode())
                else:
                    usernames[index] = new_name
                    broadcast(f"🟡 {username} is now {new_name}")
                    log(f"{username} changed name to {new_name}")
                continue

            if message == "/quit":
                remove_client(client)
                break

            # NORMAL MESSAGE
            full_msg = f"{username}: {message}"
            print(full_msg)
            log(full_msg)
            broadcast(full_msg, sender=client)

        except:
            remove_client(client)
            break

def receive():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()

    print(f"🔥 Server running on port {PORT}")

    while True:
        client, addr = server.accept()
        print("Connected:", addr)

        client.send("USERNAME".encode())
        username = client.recv(1024).decode()

        with lock:
            clients.append(client)
            usernames.append(username)

        print("User:", username)
        log(f"{username} connected from {addr}")

        broadcast(f"🟢 {username} joined the chat")

        thread = threading.Thread(target=handle_client, args=(client,))
        thread.start()

receive()
