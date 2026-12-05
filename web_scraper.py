import requests
from bs4 import BeautifulSoup
import csv
from datetime import datetime

def scrape_website(url):
    """
    Simple web scraper that extracts headlines and links from a webpage
    """
    try:
        # Send GET request to the website
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Raises an HTTPError for bad responses
        
        # Parse the HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all headlines (adjust selectors based on target website)
        headlines = soup.find_all(['h1', 'h2', 'h3'], limit=10)
        
        # Extract data
        data = []
        for i, headline in enumerate(headlines, 1):
            title = headline.get_text().strip()
            link = headline.find('a')['href'] if headline.find('a') else 'No link'
            
            data.append({
                'id': i,
                'title': title,
                'link': link,
                'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
        
        return data
        
    except requests.RequestException as e:
        print(f"Error fetching the webpage: {e}")
        return []
    except Exception as e:
        print(f"An error occurred: {e}")
        return []

def save_to_csv(data, filename):
    """
    Save scraped data to a CSV file
    """
    if not data:
        print("No data to save")
        return
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['id', 'title', 'link', 'scraped_at']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for row in data:
            writer.writerow(row)
    
    print(f"Data saved to {filename}")

# Main execution
if __name__ == "__main__":
    # Example usage - replace with the website you want to scrape
    url = "https://example-news-site.com"
    
    print("Starting web scraping...")
    scraped_data = scrape_website(url)
    
    if scraped_data:
        print(f"Scraped {len(scraped_data)} items")
        save_to_csv(scraped_data, 'scraped_data.csv')
    else:
        print("No data was scraped")
