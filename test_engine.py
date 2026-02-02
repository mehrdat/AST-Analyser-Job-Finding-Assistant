from analyzer import ResumeAnalyzer
import json

# Dummy Text for testing
dummy_resume = """
John Doe
Data Scientist | Machine Learning Engineer
Experience:
Senior Data Scientist @ Tech Corp (Jan 2020 - Present)
- Improved model accuracy by 15% using PyTorch and TensorFlow.
- Deployed NLP models for sentiment analysis.
- Led a team of 3 engineers.
Education:
Master of Science in Computer Science, MIT (2018)
Skills:
Python, SQL, AWS, Docker, Git, Communication, Leadership.
"""

dummy_jd = """
We are looking for a Data Scientist to join our AI team.
Requirements:
- Strong experience with Python and SQL.
- Experience with Deep Learning frameworks like PyTorch or TensorFlow.
- Knowledge of AWS and Docker is a plus.
- MS degree preferred.
- Good communication skills.
"""

def test_analyzer():
    print("Running Analyzer Test...")
    analyzer = ResumeAnalyzer(dummy_resume, dummy_jd)
    results = analyzer.analyze()
    
    print("\nResults:")
    print(json.dumps(results, indent=2))
    
    # Basic Assertions
    assert results['hard_skills_score'] > 0, "Hard skills should be detected"
    assert "python" in results['details']['hard_skills_found'], "Python should be found"
    assert results['education_score'] >= 80, "Masters should be detected"
    assert results['quantification_score'] >= 20, "15% improvement should be detected"
    
    print("\n✅ Test Passed!")

if __name__ == "__main__":
    test_analyzer()
