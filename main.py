# CEN437 Network Programming Project 03 - Part A
# Student: Zeynep Ceren Kocaoğlu
import os
import sys
from modules import broadcast_messenger
from modules import port_scanner
from modules import device_scanner
from modules import file_transfer
from modules import web_crawler
from modules import wikipedia_fetcher

def clear_screen():
    # ekranı temizle
    os.system('cls' if os.name == 'nt' else 'clear')

def show_menu():
    clear_screen()
    print("=" * 50)
    print("CEN437 - Network Toolkit")
    print("=" * 50)
    print()
    print("[A] Port Scanner")
    print("[B] Device Scanner")
    print("[C] File Transfer")
    print("[D] Web Crawler")
    print("[E] Wikipedia Fetcher")
    print("[F] Broadcast Messaging")
    print()
    print("[Q] Quit")
    print()
    print("=" * 50)
    
    # broadcast dinleyici durumunu goster
    if broadcast_messenger.listener_running:
        print("Broadcast Listener: ACTIVE")
    else:
        print("Broadcast Listener: INACTIVE")
    print("=" * 50)

def main():
    print("\nStarting Network Toolkit...")
    print("Starting broadcast listener...")
    
    # arka planda broadcast dinleyici baslatiliyor
    broadcast_messenger.start_listener()
    
    print("Broadcast listener started!")
    print("Program ready.\n")
    
    input("Press Enter to continue...")
    
    try:
        while True:
            show_menu()
            choice = input("\nYour choice: ").strip().upper()
            
            if choice == 'A':
                port_scanner.run()
                
            elif choice == 'B':
                device_scanner.run()
                
            elif choice == 'C':
                file_transfer.run()
                
            elif choice == 'D':
                web_crawler.run()
                
            elif choice == 'E':
                wikipedia_fetcher.run()
                
            elif choice == 'F':
                broadcast_messenger.run()
                
            elif choice == 'Q':
                print("\nShutting down...")
                broadcast_messenger.stop_listener()
                print("Goodbye!\n")
                break
                
            else:
                print("\nInvalid choice! Please try again.")
                input("Press Enter to continue...")
    
    except KeyboardInterrupt:
        print("\n\nProgram interrupted")
        broadcast_messenger.stop_listener()
        print("Goodbye!\n")
    
    except Exception as e:
        print(f"\nError occurred: {e}")
        broadcast_messenger.stop_listener()

if __name__ == "__main__":
    main()
