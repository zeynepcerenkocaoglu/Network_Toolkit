# Web Crawler / Link Downloader
# Web sayfasından linkleri çıkarır ve indirir

import requests
from bs4 import BeautifulSoup
import os
from urllib.parse import urljoin, urlparse

def get_page(url):
    # sayfayı getir
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error fetching page: {e}")
        return None

def extract_links(html, base_url, extensions=None):
    # HTML'den linkleri çıkar
    try:
        soup = BeautifulSoup(html, 'html.parser')
        links = []
        
        # tüm a taglerini bul
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(base_url, href)
            
            # extension filtresi
            if extensions:
                if any(full_url.lower().endswith(ext) for ext in extensions):
                    links.append(full_url)
            else:
                links.append(full_url)
        
        return links
    except Exception as e:
        print(f"Error parsing HTML: {e}")
        return []

def download_file(url, save_dir='downloads'):
    # dosyayı indir
    try:
        os.makedirs(save_dir, exist_ok=True)
        
        # dosya adını URL'den al
        parsed = urlparse(url)
        filename = os.path.basename(parsed.path)
        
        if not filename:
            filename = 'index.html'
        
        filepath = os.path.join(save_dir, filename)
        
        print(f"Downloading: {url}")
        
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        # dosyayı kaydet
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        file_size = os.path.getsize(filepath)
        print(f"Downloaded: {filepath} ({file_size} bytes)")
        return True
        
    except Exception as e:
        print(f"Download error: {e}")
        return False

def run():
    # modül ana fonksiyonu
    print("\n" + "="*50)
    print("WEB CRAWLER / LINK DOWNLOADER")
    print("="*50)
    print("\nExtracts links from web pages\n")
    
    while True:
        url = input("Enter URL (or 'back'): ").strip()
        
        if url.lower() == 'back':
            break
        
        if not url:
            print("Please enter a URL!")
            continue
        
        # http yoksa ekle
        if not url.startswith('http'):
            url = 'http://' + url
        
        print(f"\nFetching: {url}")
        html = get_page(url)
        
        if not html:
            print("Failed to fetch page!")
            input("\nPress Enter...")
            continue
        
        # extension filtresi
        print("\nFilter by extension:")
        print("  1. All links")
        print("  2. PDF only")
        print("  3. Images (jpg, png, gif)")
        print("  4. Custom")
        
        filter_choice = input("\nChoice (default 1): ").strip()
        
        extensions = None
        if filter_choice == '2':
            extensions = ['.pdf']
        elif filter_choice == '3':
            extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
        elif filter_choice == '4':
            ext_input = input("Enter extensions (comma separated, e.g., .pdf,.zip): ").strip()
            extensions = [e.strip() for e in ext_input.split(',')]
        
        # linkleri çıkar
        print("\nExtracting links...")
        links = extract_links(html, url, extensions)
        
        if not links:
            print("No links found!")
            input("\nPress Enter...")
            continue
        
        print(f"\nFound {len(links)} link(s):")
        for i, link in enumerate(links[:20], 1):  # ilk 20'yi göster
            print(f"  {i}. {link}")
        
        if len(links) > 20:
            print(f"  ... and {len(links) - 20} more")
        
        # indirme seçeneği
        download_choice = input("\nDownload files? (y/n): ").strip().lower()
        
        if download_choice == 'y':
            # indirilecekleri seç
            print("\nDownload:")
            print("  1. All")
            print("  2. First 10")
            print("  3. Specific numbers")
            
            dl_choice = input("\nChoice: ").strip()
            
            to_download = []
            if dl_choice == '1':
                to_download = links
            elif dl_choice == '2':
                to_download = links[:10]
            elif dl_choice == '3':
                nums = input("Enter numbers (e.g., 1,3,5): ").strip()
                try:
                    indices = [int(n.strip()) - 1 for n in nums.split(',')]
                    to_download = [links[i] for i in indices if 0 <= i < len(links)]
                except:
                    print("Invalid input!")
            
            if to_download:
                print(f"\nDownloading {len(to_download)} file(s)...")
                success = 0
                for link in to_download:
                    if download_file(link):
                        success += 1
                
                print(f"\nDownloaded {success}/{len(to_download)} files")
        
        # kaydetme seçeneği
        save_choice = input("\nSave link list to file? (y/n): ").strip().lower()
        
        if save_choice == 'y':
            try:
                os.makedirs('logs', exist_ok=True)
                filename = 'logs/links.txt'
                
                with open(filename, 'w') as f:
                    f.write(f"Links from: {url}\n")
                    f.write("="*60 + "\n\n")
                    for link in links:
                        f.write(link + "\n")
                
                print(f"Saved to: {filename}")
            except Exception as e:
                print(f"Save error: {e}")
        
        print("\n" + "-"*50)
        cont = input("Crawl another URL? (y/n): ").strip().lower()
        if cont != 'y':
            break
    
    input("\nPress Enter to return...")

if __name__ == "__main__":
    run()
