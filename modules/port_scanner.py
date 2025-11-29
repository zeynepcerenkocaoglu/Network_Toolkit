# Port Scanner Module
# TCP ve UDP portlarini tarar

import socket
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
from datetime import datetime

# yaygın portlar ve servisleri
COMMON_PORTS = {
    20: "FTP-DATA",
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    445: "SMB",
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    5900: "VNC",
    8080: "HTTP-Proxy",
    8443: "HTTPS-Alt"
}

def get_service_name(port):
    # port numarasından servis ismini getir
    if port in COMMON_PORTS:
        return COMMON_PORTS[port]
    
    try:
        service = socket.getservbyport(port)
        return service.upper()
    except:
        return "Unknown"

def scan_tcp_port(host, port, timeout=1):
    # tek bir TCP portu tara
    try:
        start = time.time()
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        
        result = sock.connect_ex((host, port))
        
        end = time.time()
        resp_time = (end - start) * 1000  # milisaniyeye cevir
        
        sock.close()
        
        if result == 0:
            service = get_service_name(port)
            return {
                'port': port,
                'protocol': 'TCP',
                'state': 'OPEN',
                'service': service,
                'response_time': round(resp_time, 2)
            }
        
        return None
        
    except:
        return None

def scan_port_range(host, start_port, end_port, protocol='tcp', timeout=1):
    # belirli bir port araligini tara
    open_ports = []
    total = end_port - start_port + 1
    completed = 0
    
    print(f"\nScanning {host}")
    print(f"Port range: {start_port}-{end_port} ({total} ports)")
    print(f"Protocol: {protocol.upper()}")
    print(f"Timeout: {timeout}s")
    print("\nScanning...")
    print("-" * 50)
    
    with ThreadPoolExecutor(max_workers=100) as executor:
        futures = []
        
        # TCP tarama
        if protocol in ['tcp', 'both']:
            for port in range(start_port, end_port + 1):
                future = executor.submit(scan_tcp_port, host, port, timeout)
                futures.append(future)
        
        # tamamlananları işle
        for future in as_completed(futures):
            completed += 1
            
            # ilerlemeyi goster
            if completed % 50 == 0 or completed == len(futures):
                progress = (completed / len(futures)) * 100
                print(f"Progress: {completed}/{len(futures)} ({progress:.1f}%)", end='\r')
            
            result = future.result()
            if result:
                open_ports.append(result)
                print(f"\nOPEN: Port {result['port']}/{result['protocol']} - {result['service']} ({result['response_time']}ms)")
    
    print("\n" + "-" * 50)
    return open_ports

def display_results(open_ports, scan_time):
    # sonuçları göster
    print("\n" + "="*60)
    print("SCAN RESULTS")
    print("="*60)
    
    if not open_ports:
        print("\nNo open ports found!")
    else:
        # port numarasına göre sırala
        open_ports.sort(key=lambda x: x['port'])
        
        print(f"\nFound {len(open_ports)} open port(s):\n")
        print(f"{'Port':<8} {'Protocol':<10} {'State':<8} {'Service':<20} {'Response':<10}")
        print("-" * 60)
        
        for p in open_ports:
            print(f"{p['port']:<8} {p['protocol']:<10} {p['state']:<8} {p['service']:<20} {p['response_time']}ms")
    
    print("="*60)
    print(f"Scan time: {scan_time:.2f} seconds")
    print("="*60)

def save_results(host, open_ports, scan_time):
    # sonuclari dosyaya kaydet
    import os
    
    try:
        os.makedirs('logs', exist_ok=True)
        filename = 'logs/port_scan.txt'
        
        with open(filename, 'w') as f:
            f.write("Port Scanner Results\n")
            f.write("="*60 + "\n\n")
            f.write(f"Target: {host}\n")
            f.write(f"Scan Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Duration: {scan_time:.2f} seconds\n")
            f.write(f"Open Ports: {len(open_ports)}\n")
            f.write("="*60 + "\n\n")
            
            if open_ports:
                open_ports.sort(key=lambda x: x['port'])
                
                f.write(f"{'Port':<8} {'Protocol':<10} {'State':<8} {'Service':<20} {'Response':<10}\n")
                f.write("-" * 60 + "\n")
                
                for p in open_ports:
                    f.write(f"{p['port']:<8} {p['protocol']:<10} {p['state']:<8} {p['service']:<20} {p['response_time']}ms\n")
            else:
                f.write("No open ports found.\n")
            
            f.write("\n" + "="*60 + "\n")
        
        return filename
    except Exception as e:
        print(f"Error saving file: {e}")
        return None

def run():
    # modul ana fonksiyonu
    print("\n" + "="*50)
    print("PORT SCANNER")
    print("="*50)
    print("\nScans for open ports and identifies services.")
    print("WARNING: Only scan systems you own!\n")
    
    while True:
        # hedef al
        target = input("Target IP/hostname (or 'back'): ").strip()
        
        if target.lower() == 'back':
            break
        
        if not target:
            print("Please enter a valid target!")
            continue
        
        # bağlantıyı test et
        print(f"\nTesting connection to {target}...")
        try:
            socket.gethostbyname(target)
            print("Host is reachable!")
        except:
            print("Warning: Could not resolve hostname")
        
        # port aralığı seç
        print("\nPort Range:")
        print("  1. Well-known (1-1023)")
        print("  2. Common services (20-1000) [RECOMMENDED]")
        print("  3. Extended (1-5000)")
        print("  4. Custom range")
        
        choice = input("\nSelect (1-4, default 2): ").strip()
        
        if choice == '1':
            start_port, end_port = 1, 1023
        elif choice == '3':
            start_port, end_port = 1, 5000
        elif choice == '4':
            try:
                start_port = int(input("  Start port: "))
                end_port = int(input("  End port: "))
                
                if start_port < 1 or end_port > 65535 or start_port > end_port:
                    print("Invalid range! (1-65535)")
                    input("\nPress Enter...")
                    continue
            except:
                print("Invalid input!")
                input("\nPress Enter...")
                continue
        else:
            start_port, end_port = 20, 1000
        
        # protocol seç
        print("\nProtocol:")
        print("  1. TCP (recommended)")
        print("  2. Both TCP and UDP")
        
        proto_choice = input("\nSelect (1-2, default 1): ").strip()
        protocol = 'both' if proto_choice == '2' else 'tcp'
        
        # timeout
        timeout_input = input("\nTimeout in seconds (default 1): ").strip()
        timeout = float(timeout_input) if timeout_input else 1.0
        
        # tarama yap
        print("\n" + "="*50)
        start_time = time.time()
        
        open_ports = scan_port_range(target, start_port, end_port, protocol, timeout)
        
        end_time = time.time()
        scan_time = end_time - start_time
        
        # sonuçları göster
        display_results(open_ports, scan_time)
        
        # kaydetmek ister misin
        if open_ports:
            save_choice = input("\nSave results? (y/n): ").strip().lower()
            
            if save_choice == 'y':
                filename = save_results(target, open_ports, scan_time)
                if filename:
                    print(f"Saved to: {filename}")
        
        print("\n" + "-"*50)
        cont = input("Scan another? (y/n): ").strip().lower()
        if cont != 'y':
            break
    
    input("\nPress Enter to return...")

if __name__ == "__main__":
    run()
