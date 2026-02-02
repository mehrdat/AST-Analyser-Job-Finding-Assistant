import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from utils import extract_text_from_pdf, clean_text
from analyzer import ResumeAnalyzer
import time

# Page Config
st.set_page_config(
    page_title="AST Resume Intelligence",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for "Wow" factor
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
        color: #fafafa;
    }
    .stButton>button {
        width: 100%;
        background-color: #ff4b4b;
        color: white;
        border-radius: 10px;
        height: 50px;
        font-size: 18px;
        font-weight: bold;
    }
    .metric-card {
        background-color: #262730;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.5);
        text-align: center;
    }
    h1, h2, h3 {
        font-family: 'Helvetica Neue', sans-serif;
    }
    .highlight {
        color: #ff4b4b;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("🚀 AI Resume Scanner")
    st.markdown("Upload your CV and the Job Description to get an instant AI-powered match analysis.")
    
    uploaded_file = st.file_uploader("Upload Resume (PDF)", type="pdf")
    job_description = st.text_area("Paste Job Description", height=300, placeholder="Paste the full job description here...")
    
    analyze_btn = st.button("Analyze Match")
    
    st.markdown("---")
    st.info("💡 Pro Tip: Use the 'Missing Keywords' section to tailor your resume for this specific job.")

# Main Content
if not uploaded_file or not job_description:
    st.title("💡 Unlock Your Career Potential")
    st.markdown("### Welcome to the Advanced ATS System")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("#### 🔍 **Deep Analysis**")
        st.write("We analyze 10+ metrics including semantic relevance, hard skills, and experience density.")
    with col2:
        st.markdown("#### 📊 **Visual Insights**")
        st.write("Get intuitive radar charts and score gauges to understand your standing.")
    with col3:
        st.markdown("#### 🎯 **Actionable Feedback**")
        st.write("Find exactly which keywords and skills you are missing.")
    
    st.markdown("---")
    st.markdown("*Reference: 'AST' in your request refers to ATS (Applicant Tracking System).*")

if analyze_btn and uploaded_file and job_description:
    with st.spinner("🧠 Analyzing Resume vs Job Description..."):
        # Simulate processing time for effect
        time.sleep(1.5)
        
        # Extract Text
        resume_text = extract_text_from_pdf(uploaded_file)
        if resume_text.startswith("Error"):
            st.error(f"Failed to read PDF: {resume_text}")
            st.stop()
            
        resume_text = clean_text(resume_text)
        jd_text = clean_text(job_description)
        
        # Analyze
        analyzer = ResumeAnalyzer(resume_text, jd_text)
        results = analyzer.analyze()
        
        # Display Results
        st.balloons()
        
        # Top Metrics
        st.title("📊 Analysis Results")
        
        # Gauge Chart for Final Score
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = results['final_score'],
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Overall Match Score"},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "#ff4b4b"},
                'steps': [
                    {'range': [0, 50], 'color': "#3d3d3d"},
                    {'range': [50, 80], 'color': "#5e5e5e"},
                    {'range': [80, 100], 'color': "#8c8c8c"}
                ],
                'threshold': {
                    'line': {'color': "white", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        st.plotly_chart(fig_gauge, use_container_width=True)
        
        # Breakdown
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Radar Analysis")
            categories = ['Semantic', 'Keywords', 'Hard Skills', 'Soft Skills', 'Education', 'Experience', 'Quantification', 'Readability']
            values = [
                results['similarity_score'],
                results['keyword_match_score'],
                results['hard_skills_score'],
                results['soft_skills_score'],
                results['education_score'],
                results['experience_score'],
                results['quantification_score'],
                results['readability_score']
            ]
            
            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name='Your Profile',
                line_color='#ff4b4b'
            ))
            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                showlegend=False,
                margin=dict(l=40, r=40, t=40, b=40)
            )
            st.plotly_chart(fig_radar, use_container_width=True)
            
        with col2:
            st.subheader("💡 Key Insights")
            st.markdown(f"**Hard Skills Match:** {results['hard_skills_score']}%")
            st.progress(results['hard_skills_score'] / 100)
            
            st.markdown(f"**Soft Skills Match:** {results['soft_skills_score']}%")
            st.progress(results['soft_skills_score'] / 100)
            
            st.markdown(f"**Keyword Coverage:** {results['keyword_match_score']}%")
            st.progress(results['keyword_match_score'] / 100)
            
            st.markdown("---")
            if results['details']['education_details']:
                st.write(f"🎓 **Education:** {', '.join(results['details']['education_details'])}")
            if results['details']['experience_details']:
                st.write(f"📅 **Experience:** {results['details']['experience_details']}")
                
        # Detailed Sections
        st.markdown("---")
        c1, c2 = st.columns(2)
        
        with c1:
            st.error("❌ Missing Keywords (Add these!)")
            if results['details']['missing_keywords']:
                st.write(", ".join(results['details']['missing_keywords']))
            else:
                st.success("Great job! No major keywords missing.")
                
        with c2:
            st.success("✅ Hard Skills Found")
            st.write(", ".join(results['details']['hard_skills_found']))
            
        with st.expander("View Full Analysis Details"):
            st.json(results)
