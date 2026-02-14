# agents/job_matcher.py

import ollama
from typing import List, Dict, Optional
import json

class JobMatcherAgent:
    """
    AI Agent that uses Ollama to match jobs with your profile
    """
    
    def __init__(self, model: str = "llama3.2"):
        """
        Initialize Job Matcher Agent
        
        Args:
            model: Ollama model to use (llama3.2, mistral, etc.)
        """
        self.model = model
        self._check_model_availability()
    
    def _check_model_availability(self):
        """Check if the model is available locally"""
        try:
            models = ollama.list()
            available_models = [m['name'] for m in models['models']]
            
            if not any(self.model in m for m in available_models):
                print(f"⚠️  Model '{self.model}' not found. Pulling it now...")
                ollama.pull(self.model)
                print(f"✅ Model '{self.model}' downloaded successfully")
            else:
                print(f"✅ Model '{self.model}' is ready")
                
        except Exception as e:
            print(f"Error checking model: {e}")
    
    def analyze_job_match(self, job: Dict, user_skills: List[str], 
                          user_experience: str) -> Dict:
        """
        Analyze how well a job matches user profile
        
        Args:
            job: Job dictionary from database
            user_skills: List of user's skills
            user_experience: User's experience description
            
        Returns:
            Dictionary with match score and reasoning
        """
        prompt = f"""
You are an AI career advisor. Analyze how well this job matches the candidate's profile.

JOB DETAILS:
- Title: {job.get('title')}
- Company: {job.get('company')}
- Location: {job.get('location')}
- Description: {job.get('description', '')[:500]}...
- Salary: {job.get('salary')}

CANDIDATE PROFILE:
- Skills: {', '.join(user_skills)}
- Experience: {user_experience}

Provide:
1. Match Score (0-100)
2. Key matching points
3. Potential gaps or concerns
4. Application recommendation (Yes/Maybe/No)

Respond in JSON format:
{{
    "match_score": <number 0-100>,
    "matching_points": ["point1", "point2"],
    "gaps": ["gap1", "gap2"],
    "recommendation": "Yes/Maybe/No",
    "reasoning": "brief explanation"
}}
"""
        
        try:
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
                options={
                    'temperature': 0.3  # Lower temperature for more consistent output
                }
            )
            
            # Extract JSON from response
            result = self._extract_json(response['response'])
            return result
            
        except Exception as e:
            print(f"Error analyzing job match: {e}")
            return {
                'match_score': 0,
                'matching_points': [],
                'gaps': [],
                'recommendation': 'Error',
                'reasoning': str(e)
            }
    
    def _extract_json(self, text: str) -> Dict:
        """Extract JSON from model response"""
        try:
            # Try to find JSON in the response
            start = text.find('{')
            end = text.rfind('}') + 1
            
            if start != -1 and end != 0:
                json_str = text[start:end]
                return json.loads(json_str)
            else:
                # Fallback parsing
                return {
                    'match_score': 50,
                    'matching_points': ['Unable to parse'],
                    'gaps': [],
                    'recommendation': 'Maybe',
                    'reasoning': text
                }
        except json.JSONDecodeError:
            return {
                'match_score': 50,
                'matching_points': ['Parse error'],
                'gaps': [],
                'recommendation': 'Maybe',
                'reasoning': text
            }
    
    def generate_cover_letter(self, job: Dict, user_profile: Dict) -> str:
        """
        Generate a customized cover letter for a job
        
        Args:
            job: Job dictionary
            user_profile: Dictionary with user's name, skills, experience, etc.
            
        Returns:
            Generated cover letter text
        """
        prompt = f"""
Write a professional cover letter for this job application.

JOB:
- Title: {job.get('title')}
- Company: {job.get('company')}
- Description: {job.get('description', '')[:400]}

APPLICANT:
- Name: {user_profile.get('name', 'Applicant')}
- Skills: {', '.join(user_profile.get('skills', []))}
- Experience: {user_profile.get('experience', '')}

Write a concise, professional cover letter (max 3 paragraphs) that:
1. Shows enthusiasm for the role
2. Highlights relevant skills and experience
3. Explains why you're a good fit

Keep it professional but genuine.
"""
        
        try:
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
                options={'temperature': 0.7}
            )
            
            return response['response']
            
        except Exception as e:
            print(f"Error generating cover letter: {e}")
            return f"Error generating cover letter: {e}"
    
    def batch_analyze_jobs(self, jobs: List[Dict], user_skills: List[str],
                          user_experience: str) -> List[Dict]:
        """
        Analyze multiple jobs and rank them
        
        Args:
            jobs: List of job dictionaries
            user_skills: User's skills
            user_experience: User's experience
            
        Returns:
            List of jobs with match analysis, sorted by match score
        """
        analyzed_jobs = []
        
        print(f"\n🤖 Analyzing {len(jobs)} jobs with Ollama ({self.model})...\n")
        
        for i, job in enumerate(jobs, 1):
            print(f"Analyzing job {i}/{len(jobs)}: {job.get('title')}...")
            
            analysis = self.analyze_job_match(job, user_skills, user_experience)
            
            job_with_analysis = {
                **job,
                'match_score': analysis.get('match_score', 0),
                'matching_points': analysis.get('matching_points', []),
                'gaps': analysis.get('gaps', []),
                'recommendation': analysis.get('recommendation', 'Maybe'),
                'reasoning': analysis.get('reasoning', '')
            }
            
            analyzed_jobs.append(job_with_analysis)
        
        # Sort by match score (highest first)
        analyzed_jobs.sort(key=lambda x: x.get('match_score', 0), reverse=True)
        
        print(f"\n✅ Analysis complete!")
        return analyzed_jobs


# Example usage
if __name__ == "__main__":
    from database.db_manager import JobDatabase
    
    # Initialize
    matcher = JobMatcherAgent(model="llama3.2")
    db = JobDatabase()
    
    # Get jobs from database
    jobs = db.get_all_jobs(limit=5)
    
    if not jobs:
        print("No jobs in database. Run the scraper first!")
    else:
        # Your profile
        user_profile = {
            'name': 'Your Name',
            'skills': ['Python', 'Django', 'REST APIs', 'PostgreSQL', 'Docker'],
            'experience': '3 years of backend development with Python and Django'
        }
        
        # Analyze jobs
        analyzed = matcher.batch_analyze_jobs(
            jobs=jobs,
            user_skills=user_profile['skills'],
            user_experience=user_profile['experience']
        )
        
        # Display results
        print("\n" + "="*70)
        print("TOP MATCHING JOBS:")
        print("="*70)
        
        for i, job in enumerate(analyzed[:5], 1):
            print(f"\n{i}. {job['title']} at {job['company']}")
            print(f"   Match Score: {job['match_score']}/100")
            print(f"   Recommendation: {job['recommendation']}")
            print(f"   Reasoning: {job['reasoning'][:150]}...")
            
            if job['matching_points']:
                print(f"   ✅ Matches: {', '.join(job['matching_points'][:3])}")
            if job['gaps']:
                print(f"   ⚠️  Gaps: {', '.join(job['gaps'][:2])}")
        
        # Generate cover letter for top match
        if analyzed:
            print("\n" + "="*70)
            print("SAMPLE COVER LETTER (Top Match):")
            print("="*70)
            
            cover_letter = matcher.generate_cover_letter(
                job=analyzed[0],
                user_profile=user_profile
            )
            print(cover_letter)
    
    db.close()

    