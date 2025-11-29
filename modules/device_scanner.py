# Network Device Scanner
# Ağdaki aktif cihazları bulur

import socket
import subprocess
import platform
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

def get_local_ip():
    # kendi IP adresimizi bul
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except:
        return "127.0.0.1"

def get_subnet(ip):
    # subnet'i bul (/24 varsayıyoruz)
    parts = ip.split('.')
    return f"{parts[0]}.{parts[1]}.{parts[2]}"

def ping_host(ip, timeout=1):
    # host'u pingleyerek kontrol et
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    timeout_param = '-w' if platform.system().lower() == 'windows' else '-W'
    
    if platform.system().lower() == 'windows':
        command = ['ping', param, '1', timeout_param, str(timeout * 1000), ip]
    else:
        command = ['ping', param, '1', timeout_param, str(timeout), ip]
    
    try:
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout + 1)
        return result.returncode == 0
    except:
        return False

def tcp_check(ip, port=80, timeout=0.5):
    # TCP bağlantısı dene (ping alternatifi)
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((ip, port))
        sock.close()
        return result == 0
    except:
        return False

def check_ports(ip, timeout=0.3):
    # yaygın portları kontrol et
    ports = [80, 443, 22, 21, 445, 3389, 8080]
    
    for port in ports:
        if tcp_check(ip, port, timeout):
            return True
    return False

def get_hostname(ip):
    # IP için hostname bul
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        return hostname
    except:
        return "Unknown"

def scan_ip(ip, method='ping'):
    # tek bir IP'yi tara
    try:
        is_alive = False
        
        if method == 'ping':
            is_alive = ping_host(ip, timeout=1)
        elif method == 'tcp':
            is_alive = check_ports(ip, timeout=0.3)
        elif method == 'both':
            is_alive = ping_host(ip, timeout=1) or check_ports(ip, timeout=0.3)
        
        if is_alive:
            hostname = get_hostname(ip)
            return {
                'ip': ip,
                'hostname': hostname,
                'status': 'ACTIVE'
            }
        
        return None
        
    except:
        return None

def scan_network(subnet, start_range=1, end_range=254, method='ping'):
    # tüm subnet'i tara
    active_devices = []
    total = end_range - start_range + 1
    completed = 0
    
    print(f"\nScanning network: {subnet}.0/24")
    print(f"IP range: {subnet}.{start_range} - {subnet}.{end_range}")
    print(f"Method: {method.upper()}")
    print(f"Total IPs: {total}")
    print("\nScanning...")
    print("-" * 50)
    
    with ThreadPoolExecutor(max_workers=50) as executor:
        futures = []
        
        for i in range(start_range, end_range + 1):
            ip = f"{subnet}.{i}"
            future = executor.submit(scan_ip, ip, method)
            futures.append(future)
        
        for future in as_completed(futures):
            completed += 1
            
            # ilerlemeyi göster
            if completed % 10 == 0 or completed == total:
                progress = (completed / total) * 100
                print(f"Progress: {completed}/{total} ({progress:.1f}%)", end='\r')
            
            result = future.result()
            if result:
                active_devices.append(result)
                print(f"\nFOUND: {result['ip']} - {result['hostname']}")
    
    print("\n" + "-" * 50)
    return active_devices

def display_results(devices):
    # sonuçları göster
    print("\n" + "="*60)
    print("ACTIVE DEVICES")
    print("="*60)
    
    if not devices:
        print("\nNo active devices found!")
    else:
        devices.sort(key=lambda x: [int(p) for p in x['ip'].split('.')])
        
        print(f"\nFound {len(devices)} active device(s):\n")
        print(f"{'IP Address':<20} {'Hostname':<30} {'Status':<10}")
        print("-" * 60)
        
        for device in devices:
            print(f"{device['ip']:<20} {device['hostname']:<30} {device['status']:<10}")
    
    print("="*60)

def save_results(devices):
    # sonuçları kaydet
    import os
    from datetime import datetime
    
    try:
        os.makedirs('logs', exist_ok=True)
        filename = 'logs/device_scan.txt'
        
        with open(filename, 'w') as f:
            f.write("Device Scanner Results\n")
            f.write("="*60 + "\n\n")
            f.write(f"Scan Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Devices Found: {len(devices)}\n")
            f.write("="*60 + "\n\n")
            
            if devices:
                devices.sort(key=lambda x: [int(p) for p in x['ip'].split('.')])
                
                f.write(f"{'IP Address':<20} {'Hostname':<30} {'Status':<10}\n")
                f.write("-" * 60 + "\n")
                
                for d in devices:
                    f.write(f"{d['ip']:<20} {d['hostname']:<30} {d['status']:<10}\n")
            else:
                f.write("No devices found.\n")
            
            f.write("\n" + "="*60 + "\n")
        
        return filename
    except Exception as e:
        print(f"Error saving: {e}")
        return None

def run():
    # modül ana fonksiyonu
    print("\n" + "="*50)
    print("NETWORK DEVICE SCANNER")
    print("="*50)
    print("\nFinds active devices on the network.\n")
    
    while True:
        # subnet seç
        print("\nSubnet Selection:")
        print("  1. Auto-detect (use local subnet)")
        print("  2. Custom subnet")
        
        choice = input("\nSelect (1-2, default 1): ").strip()
        
        if choice == '2':
            subnet = input("Enter subnet (e.g., 192.168.1): ").strip()
            
            # basit doğrulama
            parts = subnet.split('.')
            if len(parts) != 3:
                print("Invalid subnet format!")
                input("\nPress Enter...")
                continue
        else:
            # otomatik tespit
            local_ip = get_local_ip()
            subnet = get_subnet(local_ip)
            print(f"Detected subnet: {subnet}.0/24")
        
        # IP aralığı
        print("\nIP Range:")
        print("  1. Full range (1-254)")
        print("  2. Common range (1-50)")
        print("  3. Custom range")
        
        range_choice = input("\nSelect (1-3, default 1): ").strip()
        
        if range_choice == '2':
            start_range, end_range = 1, 50
        elif range_choice == '3':
            try:
                start_range = int(input("  Start (1-254): "))
                end_range = int(input("  End (1-254): "))
                
                if start_range < 1 or end_range > 254 or start_range > end_range:
                    print("Invalid range!")
                    input("\nPress Enter...")
                    continue
            except:
                print("Invalid input!")
                input("\nPress Enter...")
                continue
        else:
            start_range, end_range = 1, 254
        
        # tarama methodu
        print("\nScan Method:")
        print("  1. PING (faster)")
        print("  2. TCP probe (more reliable)")
        print("  3. Both (slowest, most thorough)")
        
        method_choice = input("\nSelect (1-3, default 1): ").strip()
        
        if method_choice == '2':
            method = 'tcp'
        elif method_choice == '3':
            method = 'both'
        else:
            method = 'ping'
        
        # taramayı başlat
        print("\n" + "="*50)
        start_time = time.time()
        
        devices = scan_network(subnet, start_range, end_range, method)
        
        end_time = time.time()
        scan_time = end_time - start_time
        
        # sonuçları göster
        display_results(devices)
        print(f"Scan time: {scan_time:.2f} seconds")
        
        # kaydet
        if devices:
            save_choice = input("\nSave results? (y/n): ").strip().lower()
            
            if save_choice == 'y':
                filename = save_results(devices)
                if filename:
                    print(f"Saved to: {filename}")
        
        print("\n" + "-"*50)
        cont = input("Scan again? (y/n): ").strip().lower()
        if cont != 'y':
            break
    
    input("\nPress Enter to return...")

if __name__ == "__main__":
    run()
