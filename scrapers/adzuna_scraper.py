# scrapers/adzuna_scraper.py

import requests
import time
from typing import List, Dict, Optional
import sys
import os

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.config import ADZUNA_APP_ID, ADZUNA_API_KEY

class AdzunaJobScraper:
    """
    Scraper for Adzuna Job API - Legal and free alternative to web scraping
    """
    
    def __init__(self, app_id: str = ADZUNA_APP_ID, api_key: str = ADZUNA_API_KEY):
        """
        Initialize Adzuna scraper with API credentials
        
        Args:
            app_id: Adzuna App ID
            api_key: Adzuna API Key
        """
        self.app_id = app_id
        self.api_key = api_key
        self.base_url = "https://api.adzuna.com/v1/api/jobs"
        self.country = "us"  # Change to 'gb' for UK, 'ca' for Canada, etc.
    
    def build_search_url(self, job_title: str, location: str, page: int = 1, 
                        results_per_page: int = 20) -> str:
        """
        Build Adzuna API URL with search parameters
        
        Args:
            job_title: Job title/keywords to search for
            location: Location (e.g., "New York" or "Remote")
            page: Page number (starts at 1)
            results_per_page: Number of results per page (max 50)
        
        Returns:
            Complete API URL
        """
        url = f"{self.base_url}/{self.country}/search/{page}"
        params = {
            'app_id': self.app_id,
            'app_key': self.api_key,
            'what': job_title,
            'where': location,
            'results_per_page': min(results_per_page, 50),
            'content-type': 'application/json'
        }
        
        # Build query string
        query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
        return f"{url}?{query_string}"
    
    def scrape_job_listings(self, job_title: str, location: str, page: int = 1) -> Dict:
        """
        Scrape job listings from Adzuna API
        
        Args:
            job_title: Job title to search
            location: Location to search
            page: Page number
            
        Returns:
            Dictionary containing jobs and metadata
        """
        url = self.build_search_url(job_title, location, page)
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            return {
                'jobs': self.extract_job_details(data.get('results', [])),
                'total_results': data.get('count', 0),
                'page': page
            }
            
        except requests.RequestException as e:
            print(f"Error fetching jobs from API: {e}")
            return {'jobs': [], 'total_results': 0, 'page': page}
    
    def extract_job_details(self, jobs_data: List[Dict]) -> List[Dict]:
        """
        Extract and format job details from API response
        
        Args:
            jobs_data: Raw jobs data from API
            
        Returns:
            List of formatted job dictionaries
        """
        formatted_jobs = []
        
        for job in jobs_data:
            formatted_job = {
                'title': job.get('title', 'N/A'),
                'company': job.get('company', {}).get('display_name', 'N/A'),
                'location': job.get('location', {}).get('display_name', 'N/A'),
                'salary_min': job.get('salary_min'),
                'salary_max': job.get('salary_max'),
                'salary': self._format_salary(job.get('salary_min'), job.get('salary_max')),
                'description': job.get('description', 'N/A'),
                'job_url': job.get('redirect_url', 'N/A'),
                'posted_date': job.get('created', 'N/A'),
                'contract_type': job.get('contract_type', 'N/A'),
                'category': job.get('category', {}).get('label', 'N/A')
            }
            formatted_jobs.append(formatted_job)
        
        return formatted_jobs
    
    def _format_salary(self, salary_min: Optional[float], salary_max: Optional[float]) -> str:
        """Format salary range as string"""
        if salary_min and salary_max:
            return f"${salary_min:,.0f} - ${salary_max:,.0f}"
        elif salary_min:
            return f"${salary_min:,.0f}+"
        elif salary_max:
            return f"Up to ${salary_max:,.0f}"
        return "Not specified"
    
    def scrape_multiple_pages(self, job_title: str, location: str, 
                             num_pages: int = 3) -> List[Dict]:
        """
        Scrape multiple pages of job listings
        
        Args:
            job_title: Job title to search
            location: Location to search
            num_pages: Number of pages to scrape
            
        Returns:
            List of all jobs from all pages
        """
        all_jobs = []
        total_available = 0
        
        for page in range(1, num_pages + 1):
            print(f"\nFetching page {page}/{num_pages}...")
            
            result = self.scrape_job_listings(job_title, location, page)
            jobs = result['jobs']
            total_available = result['total_results']
            
            print(f"Found {len(jobs)} jobs on this page")
            print(f"Total jobs available: {total_available}")
            
            all_jobs.extend(jobs)
            
            # Be respectful with API rate limits
            if page < num_pages:
                time.sleep(1)  # 1 second delay between pages
        
        print(f"\n✅ Total jobs scraped: {len(all_jobs)}")
        return all_jobs


# Example usage
if __name__ == "__main__":
    # Check if API credentials are set
    if ADZUNA_APP_ID == "your_app_id_here" or ADZUNA_API_KEY == "your_api_key_here":
        print("⚠️  ERROR: Please set your Adzuna API credentials in config/config.py")
        print("Sign up for free at: https://developer.adzuna.com/signup")
    else:
        scraper = AdzunaJobScraper()
        
        # Test the scraper
        jobs = scraper.scrape_multiple_pages(
            job_title="Python Developer",
            location="New York",
            num_pages=2
        )
        
        # Display results
        print("\n" + "="*70)
        print("SCRAPED JOBS:")
        print("="*70)
        
        for i, job in enumerate(jobs, 1):
            print(f"\n{i}. {job['title']}")
            print(f"   Company: {job['company']}")
            print(f"   Location: {job['location']}")
            print(f"   Salary: {job['salary']}")
            print(f"   Type: {job['contract_type']}")
            print(f"   Category: {job['category']}")
            print(f"   Posted: {job['posted_date']}")
            print(f"   URL: {job['job_url'][:80]}...")




if __name__ == "__main__":
    from database.db_manager import JobDatabase
    
    if ADZUNA_APP_ID == "c28f37d3":
        print("⚠️  ERROR: Please set your Adzuna API credentials in config/config.py")
    else:
        # Initialize scraper and database
        scraper = AdzunaJobScraper()
        db = JobDatabase()
        
        # Scrape jobs
        jobs = scraper.scrape_multiple_pages(
            job_title="Python Developer",
            location="New York",
            num_pages=2
        )
        
        # Save to database
        print("\n💾 Saving jobs to database...")
        inserted = db.insert_jobs_batch(jobs)
        
        # Show statistics
        stats = db.get_statistics()
        print("\n📊 Database Statistics:")
        print(f"Total jobs in database: {stats['total_jobs']}")
        print(f"Jobs applied to: {stats['applied_jobs']}")
        
        db.close()