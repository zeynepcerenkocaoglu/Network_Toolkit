"""
Module E: Wikipedia Data Fetcher
Retrieves brief summaries from Wikipedia using the Wikipedia API
"""

import requests
import json

def fetch_wikipedia_summary(keyword):
    """
    Fetch a summary from Wikipedia for the given keyword
    
    Args:
        keyword: The topic to search for
        
    Returns:
        dict: Dictionary containing title, summary, and URL
    """
    # Method 1: Try REST API first
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{keyword}"
    
    # Headers - Wikipedia requires User-Agent to prevent abuse
    headers = {
        'User-Agent': 'CEN437-NetworkToolkit/1.0 (Educational Project; Python/requests)'
    }
    
    try:
        # Make the API request with headers
        response = requests.get(url, headers=headers, timeout=10)
        
        # Check if the request was successful
        if response.status_code == 200:
            data = response.json()
            
            return {
                'success': True,
                'title': data.get('title', 'N/A'),
                'summary': data.get('extract', 'No summary available'),
                'url': data.get('content_urls', {}).get('desktop', {}).get('page', 'N/A'),
                'thumbnail': data.get('thumbnail', {}).get('source', None)
            }
        elif response.status_code == 404:
            return {
                'success': False,
                'error': 'Page not found',
                'message': f"No Wikipedia article found for '{keyword}'"
            }
        elif response.status_code == 403:
            # If 403, try alternative method
            return fetch_wikipedia_alternative(keyword, headers)
        else:
            return {
                'success': False,
                'error': f'HTTP {response.status_code}',
                'message': 'Failed to retrieve data from Wikipedia'
            }
            
    except requests.exceptions.Timeout:
        return {
            'success': False,
            'error': 'Timeout',
            'message': 'Request timed out. Please try again.'
        }
    except requests.exceptions.ConnectionError:
        return {
            'success': False,
            'error': 'Connection Error',
            'message': 'Could not connect to Wikipedia. Check your internet connection.'
        }
    except Exception as e:
        return {
            'success': False,
            'error': 'Unknown Error',
            'message': str(e)
        }

def fetch_wikipedia_alternative(keyword, headers):
    """
    Alternative method using MediaWiki API
    """
    try:
        url = "https://en.wikipedia.org/w/api.php"
        params = {
            'action': 'query',
            'format': 'json',
            'titles': keyword,
            'prop': 'extracts',
            'exintro': True,
            'explaintext': True,
            'redirects': 1
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            pages = data.get('query', {}).get('pages', {})
            
            # Get the first page
            page_id = list(pages.keys())[0]
            
            if page_id == '-1':
                return {
                    'success': False,
                    'error': 'Page not found',
                    'message': f"No Wikipedia article found for '{keyword}'"
                }
            
            page = pages[page_id]
            title = page.get('title', keyword)
            summary = page.get('extract', 'No summary available')
            url = f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"
            
            return {
                'success': True,
                'title': title,
                'summary': summary,
                'url': url,
                'thumbnail': None
            }
        else:
            return {
                'success': False,
                'error': f'HTTP {response.status_code}',
                'message': 'Failed to retrieve data from Wikipedia (alternative method)'
            }
            
    except Exception as e:
        return {
            'success': False,
            'error': 'Alternative method failed',
            'message': str(e)
        }

def display_summary(result):
    """Display the Wikipedia summary in a formatted way"""
    print("\n" + "="*60)
    
    if result['success']:
        print(f"📖 TITLE: {result['title']}")
        print("="*60)
        print(f"\n{result['summary']}")
        print("\n" + "="*60)
        print(f"🔗 Full article: {result['url']}")
        
        if result['thumbnail']:
            print(f"🖼️  Thumbnail: {result['thumbnail']}")
    else:
        print(f"❌ ERROR: {result['error']}")
        print(f"📝 {result['message']}")
    
    print("="*60)

def save_summary_to_file(keyword, result):
    """Save the summary to a text file"""
    if not result['success']:
        return False
    
    try:
        filename = f"downloads/wikipedia_{keyword.replace(' ', '_')}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"Wikipedia Summary\n")
            f.write(f"="*60 + "\n\n")
            f.write(f"Title: {result['title']}\n")
            f.write(f"URL: {result['url']}\n\n")
            f.write(f"Summary:\n")
            f.write(f"{result['summary']}\n\n")
            f.write(f"="*60 + "\n")
            f.write(f"Fetched using Wikipedia API\n")
        
        return filename
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return False

def run():
    """Module E main function"""
    print("\n" + "="*60)
    print("MODULE E: WIKIPEDIA DATA FETCHER")
    print("="*60)
    print("\nThis module retrieves summaries from Wikipedia.")
    print("Enter a topic/keyword to search for.\n")
    
    while True:
        keyword = input("Enter keyword (or 'back' to return): ").strip()
        
        if keyword.lower() == 'back':
            break
        
        if not keyword:
            print("❌ Please enter a valid keyword!")
            continue
        
        print(f"\n🔍 Searching Wikipedia for: '{keyword}'...")
        print("⏳ Please wait...")
        
        # Fetch the summary
        result = fetch_wikipedia_summary(keyword)
        
        # Display the result
        display_summary(result)
        
        # Ask if user wants to save
        if result['success']:
            save_choice = input("\n💾 Save summary to file? (y/n): ").strip().lower()
            if save_choice == 'y':
                filename = save_summary_to_file(keyword, result)
                if filename:
                    print(f"✅ Summary saved to: {filename}")
                else:
                    print("❌ Failed to save summary")
        
        print("\n" + "-"*60)
        continue_choice = input("Search another topic? (y/n): ").strip().lower()
        if continue_choice != 'y':
            break
    
    input("\nPress Enter to return to main menu...")

if __name__ == "__main__":
    run()
