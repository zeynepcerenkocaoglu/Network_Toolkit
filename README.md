# CEN437 Network Programming - Project 03 Part A

**Student:** Zeynep Ceren Kocaoğlu
**ID:** 2021555041 

---

## 📝 Project Overview

This project is a network toolkit I built for CEN437. It has 6 different network tools that all work together in one program. I tried to make each module useful and easy to use.

The coolest part is the broadcast messaging system that runs in the background all the time - so you can receive messages from other people running the program even while you're using a different tool!

## 🛠️ What's Inside

I implemented these 6 modules:

### 1. Port Scanner
This tool scans a computer or server to find which ports are open. It's pretty fast because I used threading - it can scan hundreds of ports quickly. You can choose different ranges like common ports (20-1000) or go crazy and scan all 65535 ports (but that takes forever!).

### 2. Network Device Scanner  
Finds all the devices on your network. I made it work with both ping and TCP probes because sometimes ping is blocked by firewalls. It shows you IP addresses and tries to get hostnames too.

### 3. File Transfer
A simple file server and client. You can run the server on one computer and connect from another to upload/download files. I used JSON for the protocol messages to keep it simple.

### 4. Web Crawler
Give it a URL and it pulls out all the links. You can filter by file type (like PDFs or images) and download them. I used BeautifulSoup for parsing HTML because it's way easier than regex.

### 5. Wikipedia Fetcher
Type in any topic and it searches Wikipedia and shows you a summary. I'm using the Wikipedia API for this - it's pretty straightforward.

### 6. Broadcast Messaging
This is the one that runs in the background the whole time. Send a message and everyone on your network running the program will see it pop up. It uses UDP broadcast on port 9999.

## 💻 Installation & Setup

First, make sure you have Python 3 installed. Then:

```bash
# Install the required libraries
pip install -r requirements.txt
```

That's it! The requirements are just:
- requests (for web stuff)
- beautifulsoup4 (for parsing HTML)

## 🚀 How to Run

Just run the main file:

```bash
python main.py
```

The program will:
1. Start the broadcast listener in the background
2. Show you a menu with all 6 modules
3. Let you pick which one you want to use

**Important:** The broadcast listener stays running even when you're in a different module. This is required by the project specs!

## 📚 Using Each Module

### Port Scanner
1. Select option A from menu
2. Enter target IP or hostname
3. Choose port range (I recommend option 2 for common ports)
4. Choose TCP or both TCP/UDP
5. Wait for results
6. Optionally save to logs/

### Device Scanner  
1. Select option B
2. Choose auto-detect or enter subnet manually
3. Pick IP range (1-254 scans all devices)
4. Choose scan method (ping is faster, TCP is more reliable)
5. Results show IP and hostname for each device

### File Transfer
1. Select option C
2. Choose Server or Client mode
3. **Server:** Just wait for connections
4. **Client:** Enter server IP, then choose upload/download/list
5. Files are saved in uploads/ and downloads/ folders

### Web Crawler
1. Select option D
2. Enter any website URL
3. Choose filter (all links, PDFs only, images, etc.)
4. See the list of links found
5. Download files if you want
6. Can save the link list to logs/

### Wikipedia Fetcher
1. Select option E  
2. Search for any topic
3. Choose from results
4. Read the summary
5. Save to file if needed

### Broadcast Messaging
1. Select option F
2. Type your message
3. Everyone on the network sees it!

You can also test it locally to make sure the listener is working.

## 📁 Project Structure

```
Project_A/
├── main.py              # Main program with menu
├── requirements.txt     # Dependencies
├── README.md           # This file
├── modules/            # All the modules
│   ├── port_scanner.py
│   ├── device_scanner.py
│   ├── file_transfer.py
│   ├── web_crawler.py
│   ├── wikipedia_fetcher.py
│   └── broadcast_messenger.py
├── logs/               # Saved results go here
├── uploads/            # File transfer uploads
└── downloads/          # File transfer & web crawler downloads
```

## ⚠️ Important Notes

- **Permissions:** Some features need admin/root access, especially device scanning
- **Firewall:** Your firewall might block some network operations
- **Ethics:** Only scan networks and devices you have permission to scan!
- **Port 9999:** The broadcast listener uses this port, make sure it's not blocked
- **Network Speed:** Large port scans can take a while, be patient

## 🐛 Known Issues

- Sometimes device scanner doesn't find all devices (firewall issue)
- Web crawler might fail on some websites with complex JavaScript
- File transfer needs both computers to be on same network or have open ports
- Wikipedia search only works in English



