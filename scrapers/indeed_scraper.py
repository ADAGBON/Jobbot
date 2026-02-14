# scrapers/indeed_scraper.py

import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import urlencode
from typing import List, Dict, Optional

class IndeedScraper:
    """
    Scraper for Indeed job listings with anti-detection measures
    """
    
    def __init__(self):
        self.base_url = "https://www.indeed.com/jobs"
        self.session = requests.Session()
        
        # More realistic headers
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        }
        self.session.headers.update(self.headers)
    
    def build_search_url(self, job_title: str, location: str, start: int = 0) -> str:
        """Build Indeed search URL with parameters"""
        params = {
            'q': job_title,
            'l': location,
            'start': start
        }
        return f"{self.base_url}?{urlencode(params)}"
    
    def scrape_job_listings(self, url: str) -> List[Dict]:
        """Scrape job listings from a single page"""
        try:
            # Random delay to appear more human-like
            time.sleep(random.uniform(2, 4))
            
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'lxml')
            jobs = []
            
            # Try multiple selectors as Indeed changes them frequently
            job_cards = soup.find_all('div', class_='job_seen_beacon')
            
            if not job_cards:
                job_cards = soup.find_all('td', class_='resultContent')
            
            if not job_cards:
                job_cards = soup.find_all('div', attrs={'data-testid': 'slider_item'})
            
            print(f"Found {len(job_cards)} job listings on this page")
            
            for card in job_cards:
                job_data = self.extract_job_details(card)
                if job_data:
                    jobs.append(job_data)
            
            return jobs
            
        except requests.RequestException as e:
            print(f"Error fetching URL {url}: {e}")
            return []
    
    def extract_job_details(self, job_card_html) -> Optional[Dict]:
        """Extract job details from a single job card HTML element"""
        try:
            job_data = {}
            
            # Extract job title
            title_elem = job_card_html.find('h2', class_='jobTitle')
            if title_elem:
                title_link = title_elem.find('a')
                job_data['title'] = title_link.get_text(strip=True) if title_link else title_elem.get_text(strip=True)
                job_data['job_url'] = 'https://www.indeed.com' + title_link['href'] if title_link and title_link.get('href') else None
            else:
                job_data['title'] = 'N/A'
            
            # Extract company name
            company_elem = job_card_html.find('span', {'data-testid': 'company-name'})
            job_data['company'] = company_elem.get_text(strip=True) if company_elem else 'N/A'
            
            # Extract location
            location_elem = job_card_html.find('div', {'data-testid': 'text-location'})
            job_data['location'] = location_elem.get_text(strip=True) if location_elem else 'N/A'
            
            # Extract salary
            salary_elem = job_card_html.find('div', class_='salary-snippet')
            if not salary_elem:
                salary_elem = job_card_html.find('span', class_='salary-snippet')
            job_data['salary'] = salary_elem.get_text(strip=True) if salary_elem else 'Not specified'
            
            # Extract job snippet
            snippet_elem = job_card_html.find('div', class_='job-snippet')
            job_data['description'] = snippet_elem.get_text(strip=True) if snippet_elem else 'N/A'
            
            # Extract posting date
            date_elem = job_card_html.find('span', class_='date')
            job_data['posted_date'] = date_elem.get_text(strip=True) if date_elem else 'N/A'
            
            return job_data
            
        except Exception as e:
            print(f"Error extracting job details: {e}")
            return None
    
    def scrape_multiple_pages(self, job_title: str, location: str, num_pages: int = 3) -> List[Dict]:
        """Scrape multiple pages of job listings"""
        all_jobs = []
        
        for page in range(num_pages):
            start = page * 10
            url = self.build_search_url(job_title, location, start)
            
            print(f"\nScraping page {page + 1}/{num_pages}...")
            print(f"URL: {url}")
            
            jobs = self.scrape_job_listings(url)
            all_jobs.extend(jobs)
            
            # Random delay between pages
            if page < num_pages - 1:
                delay = random.uniform(3, 6)
                print(f"Waiting {delay:.1f} seconds before next page...")
                time.sleep(delay)
        
        print(f"\nTotal jobs scraped: {len(all_jobs)}")
        return all_jobs


if __name__ == "__main__":
    scraper = IndeedScraper()
    
    jobs = scraper.scrape_multiple_pages(
        job_title="Python Developer",
        location="New York, NY",
        num_pages=2
    )
    
    print("\n" + "="*50)
    print("SCRAPED JOBS:")
    print("="*50)
    
    for i, job in enumerate(jobs, 1):
        print(f"\n{i}. {job['title']}")
        print(f"   Company: {job['company']}")
        print(f"   Location: {job['location']}")
        print(f"   Salary: {job['salary']}")