import socket
import threading
import os

username = input("Choose a username: ")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(("127.0.0.1", 9999))

def receive():
    while True:
        try:
            message = client.recv(1024).decode()

            if message == "USERNAME":
                client.send(username.encode())
            else:
                print(message)
        except:
            print("Disconnected from server")
            client.close()
            break

def write():
    while True:
        try:
            message = input()
            client.send(message.encode())

            if message == "/quit":
                client.close()
                os._exit(0)
        except:
            break

threading.Thread(target=receive).start()
threading.Thread(target=write).start()
