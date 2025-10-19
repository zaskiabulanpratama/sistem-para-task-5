import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox, simpledialog
from datetime import datetime

HOST = '127.0.0.1'
PORT = 55555

class ChatClient:
    def __init__(self, master):
        self.master = master
        self.master.title("💬 Chat Room - Client")
        self.master.geometry("450x550")
        self.master.resizable(False, False)

        # Username prompt
        self.username = simpledialog.askstring("Username", "Masukkan username Anda:")
        if not self.username:
            messagebox.showerror("Error", "Username tidak boleh kosong!")
            self.master.destroy()
            return

        # UI Components
        self.chat_area = scrolledtext.ScrolledText(master, wrap=tk.WORD, state='disabled', width=55, height=25)
        self.chat_area.pack(padx=10, pady=10)

        self.entry_message = tk.Entry(master, width=40)
        self.entry_message.pack(side=tk.LEFT, padx=(10, 0), pady=5)
        self.entry_message.bind("<Return>", self.send_message)

        self.btn_send = tk.Button(master, text="Kirim", command=self.send_message)
        self.btn_send.pack(side=tk.RIGHT, padx=(0, 10), pady=5)

        # Warna untuk pesan
        self.chat_area.tag_config('me', foreground='blue')
        self.chat_area.tag_config('system', foreground='gray')
        self.chat_area.tag_config('other', foreground='black')

        # Socket setup
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.client.connect((HOST, PORT))
        except:
            messagebox.showerror("Koneksi Gagal", "Tidak dapat terhubung ke server.")
            self.master.destroy()
            return

        # Thread untuk menerima pesan
        self.receive_thread = threading.Thread(target=self.receive_messages)
        self.receive_thread.daemon = True
        self.receive_thread.start()

    def receive_messages(self):
        """Terima pesan dari server"""
        while True:
            try:
                message = self.client.recv(1024).decode('utf-8')
                if message == 'USERNAME':
                    self.client.send(self.username.encode('utf-8'))
                else:
                    self.display_message(message, tag='other')
            except:
                self.display_message("⚠️ Koneksi ke server terputus.", tag='system')
                self.client.close()
                break

    def send_message(self, event=None):
        """Kirim pesan ke server"""
        message = self.entry_message.get()
        if message.strip():
            timestamp = datetime.now().strftime("%H:%M")
            full_message = f"{self.username} ({timestamp}): {message}"
            try:
                # tampilkan langsung di GUI
                self.display_message(full_message, tag='me')

                # kirim ke server
                self.client.send(full_message.encode('utf-8'))
                self.entry_message.delete(0, tk.END)
            except:
                messagebox.showerror("Error", "Tidak dapat mengirim pesan.")
                self.master.destroy()

    def display_message(self, message, tag='other'):
        """Tampilkan pesan ke area chat dengan tag warna"""
        self.chat_area.config(state='normal')
        self.chat_area.insert(tk.END, message + "\n", tag)
        self.chat_area.yview(tk.END)
        self.chat_area.config(state='disabled')

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatClient(root)
    root.mainloop()
