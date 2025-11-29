# File Transfer Module
# TCP üzerinden dosya gönderimi

import socket
import os
import json
import threading
import time

BUFFER_SIZE = 4096
PORT = 8888
UPLOAD_DIR = 'uploads'
DOWNLOAD_DIR = 'downloads'

def make_dirs():
    # gerekli klasörleri oluştur
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def format_size(bytes):
    # byte'ı okunabilir hale getir
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes < 1024.0:
            return f"{bytes:.2f} {unit}"
        bytes /= 1024.0
    return f"{bytes:.2f} TB"

def send_msg(sock, message):
    # mesaj gönder
    try:
        data = json.dumps(message).encode('utf-8')
        length = len(data)
        sock.sendall(length.to_bytes(4, byteorder='big'))
        sock.sendall(data)
        return True
    except Exception as e:
        print(f"Send error: {e}")
        return False

def recv_msg(sock):
    # mesaj al
    try:
        length_bytes = sock.recv(4)
        if not length_bytes:
            return None
        
        length = int.from_bytes(length_bytes, byteorder='big')
        
        data = b''
        while len(data) < length:
            chunk = sock.recv(min(length - len(data), BUFFER_SIZE))
            if not chunk:
                return None
            data += chunk
        
        return json.loads(data.decode('utf-8'))
    except Exception as e:
        print(f"Receive error: {e}")
        return None

def send_file(sock, filepath):
    # dosya gönder
    try:
        size = os.path.getsize(filepath)
        name = os.path.basename(filepath)
        
        # dosya bilgisi gönder
        info = {'filename': name, 'size': size}
        if not send_msg(sock, info):
            return False
        
        # dosya verisi gönder
        with open(filepath, 'rb') as f:
            sent = 0
            while sent < size:
                chunk = f.read(BUFFER_SIZE)
                if not chunk:
                    break
                
                sock.sendall(chunk)
                sent += len(chunk)
                
                progress = (sent / size) * 100
                print(f"\rUploading: {progress:.1f}% ({format_size(sent)}/{format_size(size)})", end='')
        
        print()
        return True
    except Exception as e:
        print(f"\nSend file error: {e}")
        return False

def recv_file(sock, save_dir):
    # dosya al
    try:
        # dosya bilgisini al
        info = recv_msg(sock)
        if not info:
            return False
        
        name = info['filename']
        size = info['size']
        
        path = os.path.join(save_dir, name)
        
        print(f"\nDownloading: {name} ({format_size(size)})")
        
        # dosya verisini al
        with open(path, 'wb') as f:
            received = 0
            while received < size:
                chunk = sock.recv(min(size - received, BUFFER_SIZE))
                if not chunk:
                    break
                
                f.write(chunk)
                received += len(chunk)
                
                progress = (received / size) * 100
                print(f"\rDownloading: {progress:.1f}% ({format_size(received)}/{format_size(size)})", end='')
        
        print()
        
        if received == size:
            print(f"Downloaded to: {path}")
            return True
        else:
            print("Download incomplete!")
            return False
    except Exception as e:
        print(f"\nReceive file error: {e}")
        return False

def list_files(directory):
    # klasördeki dosyaları listele
    try:
        files = []
        if os.path.exists(directory):
            for f in os.listdir(directory):
                path = os.path.join(directory, f)
                if os.path.isfile(path):
                    size = os.path.getsize(path)
                    files.append({'name': f, 'size': size})
        return files
    except:
        return []

# SERVER fonksiyonları
def handle_client(client_sock, addr):
    # istemciyi ele al
    print(f"\nClient connected: {addr}")
    
    try:
        while True:
            # komut al
            cmd = recv_msg(client_sock)
            if not cmd:
                break
            
            command = cmd.get('command', '')
            
            if command == 'LIST':
                # dosya listesi gönder
                files = list_files(UPLOAD_DIR)
                send_msg(client_sock, {'files': files})
                
            elif command == 'DOWNLOAD':
                # dosya gönder
                filename = cmd.get('filename', '')
                filepath = os.path.join(UPLOAD_DIR, filename)
                
                if os.path.exists(filepath):
                    print(f"Sending file: {filename}")
                    send_file(client_sock, filepath)
                else:
                    print(f"File not found: {filename}")
                    send_msg(client_sock, {'error': 'File not found'})
                    
            elif command == 'UPLOAD':
                # dosya al
                print("Receiving file...")
                recv_file(client_sock, UPLOAD_DIR)
                send_msg(client_sock, {'status': 'ok'})
                
            elif command == 'EXIT':
                break
    
    except Exception as e:
        print(f"Error handling client: {e}")
    
    finally:
        client_sock.close()
        print(f"Client disconnected: {addr}")

def start_server():
    # sunucuyu başlat
    make_dirs()
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind(('0.0.0.0', PORT))
        server.listen(5)
        
        print(f"\nFile Transfer Server running on port {PORT}")
        print(f"Upload directory: {UPLOAD_DIR}")
        print("Waiting for connections...\n")
        print("Press Ctrl+C to stop")
        
        while True:
            client_sock, addr = server.accept()
            # her istemci için yeni thread
            thread = threading.Thread(target=handle_client, args=(client_sock, addr))
            thread.daemon = True
            thread.start()
    
    except KeyboardInterrupt:
        print("\n\nServer stopped")
    except Exception as e:
        print(f"Server error: {e}")
    finally:
        server.close()

# CLIENT fonksiyonları
def client_menu(sock):
    # istemci menüsü
    while True:
        print("\n" + "="*40)
        print("FILE TRANSFER CLIENT")
        print("="*40)
        print("[1] List files on server")
        print("[2] Download file")
        print("[3] Upload file")
        print("[4] Disconnect")
        print("="*40)
        
        choice = input("\nChoice: ").strip()
        
        if choice == '1':
            # dosyaları listele
            send_msg(sock, {'command': 'LIST'})
            response = recv_msg(sock)
            
            if response:
                files = response.get('files', [])
                if files:
                    print("\nAvailable files:")
                    for i, f in enumerate(files, 1):
                        print(f"  {i}. {f['name']} ({format_size(f['size'])})")
                else:
                    print("\nNo files available")
        
        elif choice == '2':
            # dosya indir
            filename = input("Filename to download: ").strip()
            
            send_msg(sock, {'command': 'DOWNLOAD', 'filename': filename})
            recv_file(sock, DOWNLOAD_DIR)
        
        elif choice == '3':
            # dosya yükle
            filepath = input("File path to upload: ").strip()
            
            if os.path.exists(filepath):
                send_msg(sock, {'command': 'UPLOAD'})
                send_file(sock, filepath)
                recv_msg(sock)  # onay al
            else:
                print("File not found!")
        
        elif choice == '4':
            send_msg(sock, {'command': 'EXIT'})
            break
        
        else:
            print("Invalid choice!")

def start_client():
    # istemciyi başlat
    make_dirs()
    
    host = input("Server IP (default localhost): ").strip()
    if not host:
        host = 'localhost'
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        print(f"\nConnecting to {host}:{PORT}...")
        sock.connect((host, PORT))
        print("Connected!")
        
        client_menu(sock)
        
    except Exception as e:
        print(f"Connection error: {e}")
    finally:
        sock.close()
        print("Disconnected")

def run():
    # modül ana fonksiyonu
    print("\n" + "="*40)
    print("FILE TRANSFER")
    print("="*40)
    print("\nTransfer files over TCP\n")
    
    while True:
        print("Mode:")
        print("  [1] Start Server")
        print("  [2] Start Client")
        print("  [3] Back to menu")
        
        choice = input("\nChoice: ").strip()
        
        if choice == '1':
            start_server()
            break
        elif choice == '2':
            start_client()
            break
        elif choice == '3':
            break
        else:
            print("Invalid choice!")
    
    input("\nPress Enter to return...")

if __name__ == "__main__":
    run()
