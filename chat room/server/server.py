import socket
import threading

HOST = '127.0.0.1'
PORT = 55555

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

clients = []
usernames = []

def broadcast(message, sender=None):
    for client in clients:
        if client != sender:
            try:
                client.send(message)
            except:
                remove_client(client)

def handle_client(client):
    while True:
        try:
            message = client.recv(1024)
            if not message:
                break
            broadcast(message, sender=client)
        except:
            break
    remove_client(client)

def remove_client(client):
    if client in clients:
        index = clients.index(client)
        username = usernames[index]
        broadcast(f"📢 {username} keluar dari chat.\n".encode('utf-8'))
        clients.remove(client)
        usernames.remove(username)
        client.close()

def receive_connections():
    print(f"Server berjalan di {HOST}:{PORT}")
    while True:
        client, address = server.accept()
        print(f"Terhubung dengan {address}")
        client.send("USERNAME".encode('utf-8'))
        username = client.recv(1024).decode('utf-8')
        usernames.append(username)
        clients.append(client)
        print(f"{username} bergabung.")
        broadcast(f"📢 {username} bergabung ke chat!\n".encode('utf-8'))
        client.send("✅ Terhubung ke server!\n".encode('utf-8'))

        thread = threading.Thread(target=handle_client, args=(client,))
        thread.start()

receive_connections()
