import re
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from collections import Counter

# Load NLP model (cached)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # Fallback if model isn't downloaded yet, although it should be by the time this runs
    # We can handle this in the app startup
    nlp = None

HARD_SKILLS = {
    "python", "r", "sql", "java", "scala", "c++", "aws", "azure", "gcp",
    "docker", "kubernetes", "git", "linux", "spark", "hadoop", "hive",
    "kafka", "airflow", "tensorflow", "keras", "pytorch", "scikit-learn",
    "pandas", "numpy", "matplotlib", "seaborn", "tableau", "powerbi",
    "flask", "django", "fastapi", "html", "css", "javascript", "react",
    "node.js", "mongodb", "postgresql", "mysql", "redis", "elasticsearch",
    "machine learning", "deep learning", "nlp", "computer vision",
    "reinforcement learning", "generative ai", "llm", "transformers",
    "bert", "gpt", "opencv", "nltk", "spacy", "streamlit"
}

SOFT_SKILLS = {
    "communication", "teamwork", "leadership", "problem solving",
    "critical thinking", "creativity", "adaptability", "time management",
    "project management", "collaboration", "emotional intelligence",
    "negotiation", "presentation", "mentoring", "agile", "scrum",
    "active listening", "storytelling"
}

class ResumeAnalyzer:
    def __init__(self, resume_text, jd_text):
        self.resume_text = resume_text.lower()
        self.jd_text = jd_text.lower()
        self.resume_doc = nlp(self.resume_text) if nlp else None
        self.jd_doc = nlp(self.jd_text) if nlp else None

    def calculate_similarity(self):
        """Calculates Cosine Similarity between Resume and JD using TF-IDF."""
        documents = [self.resume_text, self.jd_text]
        tfidf_vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = tfidf_vectorizer.fit_transform(documents)
        similarity_score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return round(similarity_score * 100, 2)

    def extract_skills(self, text, skill_set):
        found_skills = set()
        for skill in skill_set:
            if re.search(r'\b' + re.escape(skill) + r'\b', text):
                found_skills.add(skill)
        return list(found_skills)

    def analyze_keywords(self):
        """Analyzes common keywords between JD and Resume."""
        if not self.jd_doc or not self.resume_doc:
            return [], 0

        # Extract nouns and proper nouns as proxies for keywords
        jd_keywords = [token.text for token in self.jd_doc if token.pos_ in ("NOUN", "PROPN") and not token.is_stop]
        resume_keywords = [token.text for token in self.resume_doc if token.pos_ in ("NOUN", "PROPN") and not token.is_stop]
        
        jd_counter = Counter(jd_keywords)
        resume_counter = Counter(resume_keywords)
        
        # Get top 20 keywords from JD
        top_jd_keywords = [word for word, count in jd_counter.most_common(20)]
        
        matched = []
        missing = []
        
        for kw in top_jd_keywords:
            if kw in resume_counter:
                matched.append(kw)
            else:
                missing.append(kw)
                
        match_rate = (len(matched) / len(top_jd_keywords)) * 100 if top_jd_keywords else 0
        return matched, missing, round(match_rate, 2)

    def check_education(self):
        edu_score = 0
        details = []
        
        if re.search(r'\b(phd|doctorate)\b', self.resume_text):
            edu_score = 100
            details.append("PhD detected")
        elif re.search(r'\b(master|ms|msc|m\.s\.|m\.sc)\b', self.resume_text):
            edu_score = 80
            details.append("Master's detected")
        elif re.search(r'\b(bachelor|bs|bsc|b\.s\.|b\.sc)\b', self.resume_text):
            edu_score = 60
            details.append("Bachelor's detected")
        else:
            details.append("No explicit degree found")
            
        return edu_score, details

    def check_experience_density(self):
        # Look for date ranges like "2018 - 2020", "Jan 2019 - Present"
        years = re.findall(r'\b(19|20)\d{2}\b', self.resume_text)
        unique_years = sorted(set(map(int, years)))
        
        density_score = 0
        if len(unique_years) > 5:
            density_score = 100
        elif len(unique_years) > 2:
            density_score = 70
        else:
            density_score = 40
            
        return density_score, f"{len(unique_years)} unique years found"

    def check_quantification(self):
        # Look for numbers used in context of impact
        matches = re.findall(r'(\d+%|\$\d+|\d+x improvement)', self.resume_text)
        count = len(matches)
        
        score = min(count * 20, 100) # 5 matches = 100%
        return score, matches

    def check_sections(self):
        sections = ['experience', 'education', 'projects', 'skills']
        found = [s for s in sections if s in self.resume_text]
        score = (len(found) / len(sections)) * 100
        return score, found

    def get_readability(self):
        # Simplified Flesch Reading Ease approximation
        sentences = self.resume_text.count('.') + self.resume_text.count('!') + self.resume_text.count('?')
        words = len(self.resume_text.split())
        if sentences == 0: sentences = 1
        avg_sentence_length = words / sentences
        
        # Ideally, lower is easier, but for technical resumes, some complexity is expected.
        # Let's just return a "complexity score"
        if avg_sentence_length > 20:
            return 40, "Sentences potentially too long"
        elif avg_sentence_length > 10:
            return 80, "Good readability"
        else:
            return 60, "Sentences might be too short/bullety"

    def analyze(self):
        similarity = self.calculate_similarity()
        matched_kw, missing_kw, kw_score = self.analyze_keywords()
        
        hard_skills_found = self.extract_skills(self.resume_text, HARD_SKILLS)
        jd_hard_skills = self.extract_skills(self.jd_text, HARD_SKILLS)
        hard_skills_match = len(set(hard_skills_found) & set(jd_hard_skills))
        hard_skills_total = len(jd_hard_skills)
        hard_skills_score = (hard_skills_match / hard_skills_total * 100) if hard_skills_total > 0 else 0
        if hard_skills_total == 0 and len(hard_skills_found) > 0: hard_skills_score = 100 # If JD has no skills but CV does, that's good? Or neutral. Let's say good.

        soft_skills_found = self.extract_skills(self.resume_text, SOFT_SKILLS)
        soft_skills_score = min(len(soft_skills_found) * 20, 100) # Cap at 5 soft skills
        
        edu_score, edu_details = self.check_education()
        exp_score, exp_details = self.check_experience_density()
        quant_score, quant_matches = self.check_quantification()
        section_score, sections_found = self.check_sections()
        readability_score, readability_msg = self.get_readability()
        
        # Weighted Final Score
        final_score = (
            similarity * 0.25 +
            kw_score * 0.20 +
            hard_skills_score * 0.15 +
            soft_skills_score * 0.05 +
            edu_score * 0.05 +
            exp_score * 0.10 +
            quant_score * 0.10 +
            section_score * 0.05 +
            readability_score * 0.05
        )

        return {
            "final_score": round(final_score, 1),
            "similarity_score": similarity,
            "keyword_match_score": kw_score,
            "hard_skills_score": round(hard_skills_score, 1),
            "soft_skills_score": soft_skills_score,
            "education_score": edu_score,
            "experience_score": exp_score,
            "quantification_score": quant_score,
            "section_score": section_score,
            "readability_score": readability_score,
            "details": {
                "matched_keywords": matched_kw,
                "missing_keywords": missing_kw,
                "hard_skills_found": hard_skills_found,
                "jd_hard_skills": jd_hard_skills,
                "soft_skills_found": soft_skills_found,
                "education_details": edu_details,
                "experience_details": exp_details,
                "quantification_matches": quant_matches,
                "sections_found": sections_found,
                "readability_msg": readability_msg
            }
        }
