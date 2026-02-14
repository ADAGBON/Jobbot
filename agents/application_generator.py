

import unittest
from unittest.mock import Mock, patch, MagicMock
from agents.application_generator import (
    ApplicationGenerator,
    generate_cover_letter,
    tailor_resume_bullets,
    answer_screening_question
)


class TestApplicationGenerator(unittest.TestCase):
    """Test cases for the ApplicationGenerator class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.job_details = {
            "title": "Software Engineer",
            "company": "Test Corp",
            "location": "Remote",
            "description": "Build software",
            "requirements": ["Python", "AWS"]
        }
        
        self.user_profile = {
            "name": "Test User",
            "email": "test@example.com",
            "experience": [
                {
                    "title": "Developer",
                    "company": "Old Corp",
                    "duration": "2020-2023",
                    "responsibilities": ["Coded", "Deployed"]
                }
            ],
            "skills": ["Python", "JavaScript"],
            "education": "B.S. Computer Science"
        }
        
        self.job_context = {
            "title": "Software Engineer",
            "company": "Test Corp",
            "description": "Build software"
        }
    
    @patch('agents.application_generator.anthropic.Anthropic')
    def test_initialization(self, mock_anthropic):
        """Test ApplicationGenerator initialization"""
        generator = ApplicationGenerator(api_key="test-key")
        self.assertIsNotNone(generator.client)
        self.assertEqual(generator.model, "claude-sonnet-4-20250514")
    
    @patch('agents.application_generator.anthropic.Anthropic')
    def test_generate_cover_letter(self, mock_anthropic):
        """Test cover letter generation"""
        # Mock the API response
        mock_response = Mock()
        mock_response.content = [Mock(text="This is a test cover letter.")]
        mock_client = Mock()
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client
        
        generator = ApplicationGenerator(api_key="test-key")
        result = generator.generate_cover_letter(self.job_details, self.user_profile)
        
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)
        mock_client.messages.create.assert_called_once()
    
    @patch('agents.application_generator.anthropic.Anthropic')
    def test_tailor_resume_bullets(self, mock_anthropic):
        """Test resume bullet tailoring"""
        # Mock the API response
        mock_response = Mock()
        mock_response.content = [Mock(text="• First bullet\n• Second bullet\n• Third bullet")]
        mock_client = Mock()
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client
        
        generator = ApplicationGenerator(api_key="test-key")
        job_requirements = ["Python", "AWS"]
        user_experience = self.user_profile["experience"]
        
        result = generator.tailor_resume_bullets(job_requirements, user_experience)
        
        self.assertIsInstance(result, list)
        self.assertGreater(len(result), 0)
        mock_client.messages.create.assert_called_once()
    
    @patch('agents.application_generator.anthropic.Anthropic')
    def test_answer_screening_question(self, mock_anthropic):
        """Test screening question answering"""
        # Mock the API response
        mock_response = Mock()
        mock_response.content = [Mock(text="This is my answer to the screening question.")]
        mock_client = Mock()
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client
        
        generator = ApplicationGenerator(api_key="test-key")
        question = "Why do you want this job?"
        
        result = generator.answer_screening_question(
            question, 
            self.user_profile, 
            self.job_context
        )
        
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)
        mock_client.messages.create.assert_called_once()
    
    def test_format_list(self):
        """Test list formatting helper"""
        generator = ApplicationGenerator(api_key="test-key")
        
        # Test with items
        items = ["Python", "JavaScript", "Go"]
        result = generator._format_list(items)
        self.assertIn("Python", result)
        self.assertIn("-", result)
        
        # Test with empty list
        result = generator._format_list([])
        self.assertEqual(result, "None provided")
    
    def test_format_experience(self):
        """Test experience formatting helper"""
        generator = ApplicationGenerator(api_key="test-key")
        
        # Test with experiences
        result = generator._format_experience(self.user_profile["experience"])
        self.assertIn("Developer", result)
        self.assertIn("Old Corp", result)
        
        # Test with no experience
        result = generator._format_experience([])
        self.assertEqual(result, "No experience provided")
    
    @patch('agents.application_generator.anthropic.Anthropic')
    def test_api_error_handling(self, mock_anthropic):
        """Test error handling when API fails"""
        # Mock an API error
        mock_client = Mock()
        mock_client.messages.create.side_effect = Exception("API Error")
        mock_anthropic.return_value = mock_client
        
        generator = ApplicationGenerator(api_key="test-key")
        result = generator.generate_cover_letter(self.job_details, self.user_profile)
        
        self.assertIn("Error", result)
    
    @patch('agents.application_generator.ApplicationGenerator')
    def test_convenience_functions(self, mock_generator_class):
        """Test convenience functions"""
        # Mock the generator instance
        mock_instance = Mock()
        mock_instance.generate_cover_letter.return_value = "Cover letter"
        mock_instance.tailor_resume_bullets.return_value = ["Bullet 1", "Bullet 2"]
        mock_instance.answer_screening_question.return_value = "Answer"
        mock_generator_class.return_value = mock_instance
        
        # Test generate_cover_letter function
        result = generate_cover_letter(self.job_details, self.user_profile)
        self.assertEqual(result, "Cover letter")
        
        # Test tailor_resume_bullets function
        result = tailor_resume_bullets(["req1"], [{"title": "Job"}])
        self.assertIsInstance(result, list)
        
        # Test answer_screening_question function
        result = answer_screening_question("Question?", self.user_profile, self.job_context)
        self.assertEqual(result, "Answer")


class TestIntegration(unittest.TestCase):
    """Integration tests (require API key)"""
    
    @unittest.skip("Requires API key - enable for integration testing")
    def test_real_api_cover_letter(self):
        """Test with real API (requires ANTHROPIC_API_KEY env var)"""
        job_details = {
            "title": "Software Engineer",
            "company": "Test Corp",
            "description": "Build great software"
        }
        
        user_profile = {
            "name": "Test User",
            "email": "test@example.com",
            "experience": [{"title": "Dev", "company": "Corp", "duration": "2020-2023"}],
            "skills": ["Python"],
            "education": "B.S. CS"
        }
        
        result = generate_cover_letter(job_details, user_profile)
        
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 100)
        self.assertNotIn("Error", result)


def run_tests():
    """Run all tests"""
    unittest.main(verbosity=2)


if __name__ == "__main__":
    run_tests()