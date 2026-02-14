
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Type hints - no actual import at module level to avoid resolution issues
JobDatabase = None


class JobAssistantOrchestrator:
    """
    Main orchestrator that coordinates all agents in the job application system.
    Manages the workflow from job search to application preparation.
    """
    
    def __init__(
        self,
        scraper=None,
        analyzer=None,
        generator=None,
        database=None
    ):
        """
        Initialize the orchestrator with all required agents.
        
        Args:
            scraper: Job scraper instance (IndeedScraper or similar)
            analyzer: Job analyzer instance (JobAnalyzer)
            generator: Application generator instance (ApplicationGenerator)
            database: Database instance (JobDatabase)
        """
        # Import here to avoid circular dependencies
        self.scraper = scraper
        self.analyzer = analyzer
        self.generator = generator
        self.db = database
        
        try:
            if not scraper:
                from scrapers.indeed_scraper import IndeedScraper
                self.scraper = IndeedScraper()
            if not analyzer:
                from agents.job_analyzer import JobAnalyzer
                self.analyzer = JobAnalyzer()
            if not generator:
                from agents.application_generator import ApplicationGenerator
                self.generator = ApplicationGenerator()
            if not database:
                try:
                    from database.job_database import JobDatabase
                    self.db = JobDatabase()
                except (ImportError, ModuleNotFoundError):
                    logger.warning("JobDatabase import failed, database features will be unavailable")
                    self.db = None
            
            logger.info("JobAssistantOrchestrator initialized successfully")
            
        except ImportError as e:
            logger.warning(f"Could not import all dependencies: {e}")
            logger.warning("Some features may not be available")
    
    def search_and_analyze_jobs(
        self,
        query: str,
        location: str,
        user_profile: Dict,
        max_results: int = 20,
        min_match_score: float = 0.6
    ) -> List[Dict]:
        """
        Complete workflow: Search jobs, analyze, score, and rank them.
        
        Args:
            query: Job search query (e.g., "Software Engineer")
            location: Job location (e.g., "San Francisco, CA")
            user_profile: User's profile with skills, experience, etc.
            max_results: Maximum number of jobs to scrape
            min_match_score: Minimum match score to include (0-1)
        
        Returns:
            List of analyzed and ranked jobs with match scores
        """
        logger.info(f"Starting job search: '{query}' in '{location}'")
        
        try:
            # Step 1: Scrape jobs
            logger.info(f"Scraping up to {max_results} jobs...")
            jobs = self._scrape_jobs(query, location, max_results)
            logger.info(f"Found {len(jobs)} jobs")
            
            if not jobs:
                logger.warning("No jobs found")
                return []
            
            # Step 2: Analyze each job
            logger.info("Analyzing jobs for fit...")
            analyzed_jobs = self._analyze_jobs(jobs, user_profile)
            
            # Step 3: Score and rank
            logger.info("Scoring and ranking jobs...")
            ranked_jobs = self._score_and_rank_jobs(analyzed_jobs, user_profile)
            
            # Step 4: Filter by minimum score
            filtered_jobs = [
                job for job in ranked_jobs 
                if job.get('match_score', 0) >= min_match_score
            ]
            
            logger.info(f"Returning {len(filtered_jobs)} jobs (min score: {min_match_score})")
            
            # Step 5: Save to database
            self._save_jobs_to_database(filtered_jobs, user_profile)
            
            return filtered_jobs
            
        except Exception as e:
            logger.error(f"Error in search_and_analyze_jobs: {str(e)}")
            raise
    
    def prepare_application(
        self,
        job_id: str,
        user_profile: Dict,
        save_to_db: bool = True
    ) -> Dict:
        """
        Prepare complete application materials for a specific job.
        
        Args:
            job_id: Unique job identifier
            user_profile: User's complete profile
            save_to_db: Whether to save application to database
        
        Returns:
            Dictionary containing all application materials:
            - cover_letter: Generated cover letter
            - resume_bullets: Tailored resume bullets
            - screening_answers: Answers to common questions
            - job_details: Job information
        """
        logger.info(f"Preparing application for job {job_id}")
        
        try:
            # Step 1: Get job details
            logger.info("Fetching job details...")
            job_details = self._get_job_details(job_id)
            
            if not job_details:
                raise ValueError(f"Job {job_id} not found")
            
            # Step 2: Generate cover letter
            logger.info("Generating cover letter...")
            cover_letter = self._generate_cover_letter(job_details, user_profile)
            
            # Step 3: Tailor resume bullets
            logger.info("Tailoring resume bullets...")
            resume_bullets = self._tailor_resume(job_details, user_profile)
            
            # Step 4: Generate screening answers (optional)
            logger.info("Generating screening question answers...")
            screening_answers = self._generate_screening_answers(job_details, user_profile)
            
            # Prepare application package
            application = {
                "job_id": job_id,
                "job_title": job_details.get("title"),
                "company": job_details.get("company"),
                "cover_letter": cover_letter,
                "resume_bullets": resume_bullets,
                "screening_answers": screening_answers,
                "job_details": job_details,
                "created_at": datetime.now().isoformat(),
                "status": "draft"
            }
            
            # Step 5: Save to database
            if save_to_db and self.db:
                logger.info("Saving application to database...")
                self._save_application_to_database(application, user_profile)
            
            logger.info("Application preparation complete")
            return application
            
        except Exception as e:
            logger.error(f"Error preparing application: {str(e)}")
            raise
    
    def get_application_status(self, job_id: str, user_id: Optional[str] = None) -> Dict:
        """
        Get the status of an application.
        
        Args:
            job_id: Job identifier
            user_id: User identifier (optional)
        
        Returns:
            Application status information
        """
        if not self.db:
            return {"error": "Database not available"}
        
        try:
            # Query database for application
            # This is a placeholder - implement based on your database schema
            application = self.db.get_application(job_id, user_id)
            return application or {"status": "not_found"}
            
        except Exception as e:
            logger.error(f"Error getting application status: {str(e)}")
            return {"error": str(e)}
    
    def bulk_prepare_applications(
        self,
        job_ids: List[str],
        user_profile: Dict,
        max_concurrent: int = 5
    ) -> List[Dict]:
        """
        Prepare applications for multiple jobs.
        
        Args:
            job_ids: List of job identifiers
            user_profile: User profile
            max_concurrent: Maximum concurrent applications to prepare
        
        Returns:
            List of prepared applications
        """
        logger.info(f"Preparing {len(job_ids)} applications...")
        
        applications = []
        for i, job_id in enumerate(job_ids[:max_concurrent]):
            try:
                logger.info(f"Preparing application {i+1}/{len(job_ids[:max_concurrent])}")
                app = self.prepare_application(job_id, user_profile, save_to_db=True)
                applications.append(app)
                
            except Exception as e:
                logger.error(f"Failed to prepare application for {job_id}: {str(e)}")
                applications.append({
                    "job_id": job_id,
                    "error": str(e),
                    "status": "failed"
                })
        
        logger.info(f"Completed {len(applications)} applications")
        return applications
    
    # Private helper methods
    
    def _scrape_jobs(self, query: str, location: str, max_results: int) -> List[Dict]:
        """Scrape jobs using the scraper agent."""
        if not self.scraper:
            logger.warning("Scraper not available, returning mock data")
            return self._get_mock_jobs(query, location, max_results)
        
        try:
            jobs = self.scraper.search_jobs(
                query=query,
                location=location,
                num_pages=max_results // 10  # Assuming ~10 jobs per page
            )
            return jobs
            
        except Exception as e:
            logger.error(f"Scraping error: {str(e)}")
            return []
    
    def _analyze_jobs(self, jobs: List[Dict], user_profile: Dict) -> List[Dict]:
        """Analyze each job for fit with user profile."""
        if not self.analyzer:
            logger.warning("Analyzer not available, returning jobs without analysis")
            return jobs
        
        analyzed_jobs = []
        for job in jobs:
            try:
                # Extract required skills from job
                required_skills = job.get('requirements', [])
                if isinstance(required_skills, str):
                    required_skills = [req.strip() for req in required_skills.split(',')]
                
                # Analyze match
                analysis = self.analyzer.analyze_job_match(
                    job_requirements=required_skills,
                    user_skills=user_profile.get('skills', []),
                    user_experience=user_profile.get('experience', [])
                )
                
                # Add analysis to job
                job['analysis'] = analysis
                analyzed_jobs.append(job)
                
            except Exception as e:
                logger.warning(f"Failed to analyze job {job.get('id')}: {str(e)}")
                job['analysis'] = {"error": str(e)}
                analyzed_jobs.append(job)
        
        return analyzed_jobs
    
    def _score_and_rank_jobs(self, jobs: List[Dict], user_profile: Dict) -> List[Dict]:
        """Score and rank jobs by match quality."""
        scored_jobs = []
        
        for job in jobs:
            try:
                # Calculate match score based on analysis
                analysis = job.get('analysis', {})
                
                # Extract score from analysis or calculate basic score
                if 'match_score' in analysis:
                    match_score = analysis['match_score']
                else:
                    match_score = self._calculate_basic_match_score(job, user_profile)
                
                job['match_score'] = match_score
                scored_jobs.append(job)
                
            except Exception as e:
                logger.warning(f"Failed to score job: {str(e)}")
                job['match_score'] = 0.0
                scored_jobs.append(job)
        
        # Sort by match score (descending)
        ranked_jobs = sorted(
            scored_jobs,
            key=lambda x: x.get('match_score', 0),
            reverse=True
        )
        
        return ranked_jobs
    
    def _calculate_basic_match_score(self, job: Dict, user_profile: Dict) -> float:
        """Calculate a basic match score based on skills overlap."""
        job_requirements = job.get('requirements', [])
        if isinstance(job_requirements, str):
            job_requirements = [req.strip().lower() for req in job_requirements.split(',')]
        else:
            job_requirements = [req.lower() for req in job_requirements]
        
        user_skills = [skill.lower() for skill in user_profile.get('skills', [])]
        
        if not job_requirements:
            return 0.5  # Neutral score if no requirements
        
        # Calculate overlap
        matches = sum(1 for req in job_requirements if any(skill in req or req in skill for skill in user_skills))
        score = matches / len(job_requirements)
        
        return round(score, 2)
    
    def _get_job_details(self, job_id: str) -> Optional[Dict]:
        """Get job details from database or scraper."""
        # Try database first
        if self.db:
            try:
                job = self.db.get_job(job_id)
                if job:
                    return job
            except Exception as e:
                logger.warning(f"Database lookup failed: {str(e)}")
        
        # Fallback to mock data
        logger.warning(f"Could not find job {job_id}, using mock data")
        return self._get_mock_job_details(job_id)
    
    def _generate_cover_letter(self, job_details: Dict, user_profile: Dict) -> str:
        """Generate cover letter using the generator agent."""
        if not self.generator:
            return "Cover letter generation not available"
        
        try:
            return self.generator.generate_cover_letter(job_details, user_profile)
        except Exception as e:
            logger.error(f"Cover letter generation failed: {str(e)}")
            return f"Error: {str(e)}"
    
    def _tailor_resume(self, job_details: Dict, user_profile: Dict) -> List[str]:
        """Tailor resume bullets using the generator agent."""
        if not self.generator:
            return ["Resume tailoring not available"]
        
        try:
            requirements = job_details.get('requirements', [])
            experience = user_profile.get('experience', [])
            
            return self.generator.tailor_resume_bullets(requirements, experience)
        except Exception as e:
            logger.error(f"Resume tailoring failed: {str(e)}")
            return [f"Error: {str(e)}"]
    
    def _generate_screening_answers(self, job_details: Dict, user_profile: Dict) -> Dict[str, str]:
        """Generate answers to common screening questions."""
        if not self.generator:
            return {}
        
        common_questions = [
            "Why do you want to work at this company?",
            "What makes you a good fit for this role?",
            "What are your salary expectations?"
        ]
        
        answers = {}
        for question in common_questions:
            try:
                answer = self.generator.answer_screening_question(
                    question,
                    user_profile,
                    job_details
                )
                answers[question] = answer
            except Exception as e:
                logger.warning(f"Failed to answer '{question}': {str(e)}")
                answers[question] = f"Error: {str(e)}"
        
        return answers
    
    def _save_jobs_to_database(self, jobs: List[Dict], user_profile: Dict) -> None:
        """Save scraped and analyzed jobs to database."""
        if not self.db:
            logger.info("Database not available, skipping save")
            return
        
        try:
            for job in jobs:
                self.db.save_job(job, user_profile.get('id'))
            logger.info(f"Saved {len(jobs)} jobs to database")
        except Exception as e:
            logger.error(f"Failed to save jobs to database: {str(e)}")
    
    def _save_application_to_database(self, application: Dict, user_profile: Dict) -> None:
        """Save application to database."""
        if not self.db:
            logger.info("Database not available, skipping save")
            return
        
        try:
            self.db.save_application(application, user_profile.get('id'))
            logger.info(f"Saved application for job {application['job_id']}")
        except Exception as e:
            logger.error(f"Failed to save application: {str(e)}")
    
    # Mock data methods (for testing without dependencies)
    
    def _get_mock_jobs(self, query: str, location: str, max_results: int) -> List[Dict]:
        """Generate mock job data for testing."""
        return [
            {
                "id": f"job_{i}",
                "title": f"{query} - Level {i}",
                "company": f"Company {chr(65 + i)}",
                "location": location,
                "description": f"Great opportunity for {query}",
                "requirements": ["Python", "SQL", "Communication"],
                "salary": f"${80000 + i*10000} - ${100000 + i*10000}",
                "url": f"https://example.com/job/{i}"
            }
            for i in range(min(max_results, 5))
        ]
    
    def _get_mock_job_details(self, job_id: str) -> Dict:
        """Generate mock job details for testing."""
        return {
            "id": job_id,
            "title": "Senior Software Engineer",
            "company": "TechCorp",
            "location": "San Francisco, CA",
            "description": "Build amazing software products",
            "requirements": ["Python", "AWS", "Microservices", "Leadership"],
            "salary": "$120,000 - $160,000",
            "url": f"https://example.com/job/{job_id}"
        }


# Convenience functions

def create_orchestrator(**kwargs) -> JobAssistantOrchestrator:
    """
    Create and initialize a JobAssistantOrchestrator instance.
    
    Args:
        **kwargs: Optional parameters to override default agents
            - scraper: Custom scraper instance
            - analyzer: Custom analyzer instance
            - generator: Custom generator instance
            - database: Custom database instance
    
    Returns:
        Initialized JobAssistantOrchestrator
    """
    return JobAssistantOrchestrator(**kwargs)


def quick_job_search(
    query: str,
    location: str,
    user_profile: Dict,
    max_results: int = 20
) -> List[Dict]:
    """
    Quick job search function.
    
    Args:
        query: Job search query
        location: Job location
        user_profile: User profile
        max_results: Maximum results to return
    
    Returns:
        List of matched jobs
    """
    orchestrator = create_orchestrator()
    return orchestrator.search_and_analyze_jobs(
        query,
        location,
        user_profile,
        max_results
    )


def quick_application_prep(job_id: str, user_profile: Dict) -> Dict:
    """
    Quick application preparation function.
    
    Args:
        job_id: Job identifier
        user_profile: User profile
    
    Returns:
        Application materials
    """
    orchestrator = create_orchestrator()
    return orchestrator.prepare_application(job_id, user_profile)