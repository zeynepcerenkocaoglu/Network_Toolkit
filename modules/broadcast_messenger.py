# Broadcast Messaging
# Ağdaki tüm programlara mesaj gönderir/alır

import socket
import threading
import time

# config
BROADCAST_PORT = 9999
BUFFER_SIZE = 1024

# global değişkenler
listener_running = False
listener_thread = None
listener_socket = None

def broadcast_listener():
    # arka planda broadcast mesajlarını dinle
    global listener_socket
    
    try:
        listener_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        listener_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener_socket.bind(('', BROADCAST_PORT))
        listener_socket.settimeout(1.0)
        
        print(f"[Broadcast] Listening on port {BROADCAST_PORT}")
        
        while listener_running:
            try:
                data, addr = listener_socket.recvfrom(BUFFER_SIZE)
                message = data.decode('utf-8')
                
                # mesajı göster
                print(f"\n\n{'='*50}")
                print("BROADCAST MESSAGE RECEIVED")
                print(f"From: {addr[0]}")
                print(f"Message: {message}")
                print("="*50)
                print("\nPress Enter to continue...", end='')
                
            except socket.timeout:
                continue
            except:
                break
        
    except Exception as e:
        print(f"[Broadcast] Listener error: {e}")
    finally:
        if listener_socket:
            listener_socket.close()

def start_listener():
    # dinleyiciyi başlat
    global listener_running, listener_thread
    
    if not listener_running:
        listener_running = True
        listener_thread = threading.Thread(target=broadcast_listener, daemon=True)
        listener_thread.start()

def stop_listener():
    # dinleyiciyi durdur
    global listener_running
    
    if listener_running:
        listener_running = False
        if listener_thread:
            listener_thread.join(timeout=2)

def send_broadcast(message):
    # broadcast mesajı gönder
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        
        # mesajı gönder
        data = message.encode('utf-8')
        sock.sendto(data, ('<broadcast>', BROADCAST_PORT))
        
        sock.close()
        return True
    except Exception as e:
        print(f"Send error: {e}")
        return False

def run():
    # modül ana fonksiyonu
    print("\n" + "="*50)
    print("BROADCAST MESSAGING")
    print("="*50)
    print("\nSend messages to all program instances on network")
    print(f"Port: {BROADCAST_PORT}\n")
    
    # dinleyici durumunu kontrol et
    if listener_running:
        print("Listener status: ACTIVE")
    else:
        print("Listener status: INACTIVE")
        print("Starting listener...")
        start_listener()
        time.sleep(0.5)
    
    print("\n" + "-"*50)
    
    while True:
        print("\nOptions:")
        print("  [1] Send broadcast message")
        print("  [2] Test local broadcast")
        print("  [3] Back to menu")
        
        choice = input("\nChoice: ").strip()
        
        if choice == '1':
            message = input("\nEnter message: ").strip()
            
            if message:
                print("Sending broadcast...")
                if send_broadcast(message):
                    print("Message sent!")
                else:
                    print("Failed to send!")
            else:
                print("Empty message!")
        
        elif choice == '2':
            # test mesajı
            test_msg = "Test broadcast message from localhost"
            print(f"\nSending test: {test_msg}")
            if send_broadcast(test_msg):
                print("Test message sent!")
                print("You should see it above if listener is working")
            else:
                print("Failed!")
        
        elif choice == '3':
            break
        
        else:
            print("Invalid choice!")
    
    input("\nPress Enter to return...")

if __name__ == "__main__":
    start_listener()
    try:
        run()
    finally:
        stop_listener()
