import streamlit as st
import os
import time
from resume.parser import ResumeParser
from resume.extractor import ResumeExtractor
from resume.profile import ProfileManager
from interview.matcher import JDMatcher
from interview.manager import InterviewManager
from interview.evaluator import InterviewEvaluator
from reports.pdf_generator import PDFReportGenerator
from config.settings import DEFAULT_MODEL, RESUMES_DIR

# Page Config
st.set_page_config(
    page_title="InterviewIQ - AI Panel Simulator",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Rich Aesthetics)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Global Background Accent */
    .stApp {
        background-color: #0F172A; /* Slate 900 Dark Mode */
        color: #F8FAFC;
    }
    
    /* SideBar Styling */
    section[data-testid="stSidebar"] {
        background-color: #1E293B; /* Slate 800 */
        border-right: 1px solid #334155;
    }
    
    /* Cards and Containers */
    .metric-card {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #38BDF8; /* Sky 400 */
        margin-bottom: 5px;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Chat Bubbles */
    .chat-bubble-agent {
        background: #1E293B;
        border: 1px solid #475569;
        border-radius: 16px 16px 16px 0px;
        padding: 15px 20px;
        margin-bottom: 15px;
        color: #F8FAFC;
        max-width: 85%;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }
    
    .chat-bubble-user {
        background: #0284C7; /* Sky 600 */
        border-radius: 16px 16px 0px 16px;
        padding: 15px 20px;
        margin-bottom: 15px;
        color: #F8FAFC;
        max-width: 85%;
        margin-left: auto;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    .speaker-tag {
        font-weight: 600;
        font-size: 0.85rem;
        margin-bottom: 4px;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    
    .speaker-tag-david { color: #F59E0B; } /* Amber */
    .speaker-tag-alex { color: #10B981; }  /* Emerald */
    .speaker-tag-sarah { color: #EC4899; } /* Pink */
    .speaker-tag-candidate { color: #E2E8F0; justify-content: flex-end; }
    
    /* Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #0284C7 0%, #0369A1 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #0ea5e9 0%, #0284C7 100%);
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(2, 132, 199, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if "step" not in st.session_state:
    st.session_state.step = "setup"
if "candidate_profile" not in st.session_state:
    st.session_state.candidate_profile = None
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""
if "job_desc" not in st.session_state:
    st.session_state.job_desc = ""
if "jd_analysis" not in st.session_state:
    st.session_state.jd_analysis = None
if "manager" not in st.session_state:
    st.session_state.manager = None
if "active_question" not in st.session_state:
    st.session_state.active_question = None
if "evaluation_report" not in st.session_state:
    st.session_state.evaluation_report = None
if "pdf_path" not in st.session_state:
    st.session_state.pdf_path = None
if "current_user_answer" not in st.session_state:
    st.session_state.current_user_answer = ""
if "candidate_name" not in st.session_state:
    st.session_state.candidate_name = "Candidate"
if "candidate_email" not in st.session_state:
    st.session_state.candidate_email = ""

# Sidebar Branding and Controls
st.sidebar.markdown("<h2 style='text-align: center;'>🎯 InterviewIQ</h2>", unsafe_allow_html=True)
st.sidebar.markdown("<p style='text-align: center; color: #94A3B8; font-size: 0.9rem;'>AI Multi-Agent Interview Panel</p>", unsafe_allow_html=True)
st.sidebar.divider()

if st.session_state.step != "setup":
    # Show active info in Sidebar during interview
    st.sidebar.subheader("Active Session Info")
    st.sidebar.info(f"**Candidate:** {st.session_state.candidate_name}\n\n**Email:** {st.session_state.candidate_email}")
    
    if st.session_state.jd_analysis:
        st.sidebar.metric(
            label="Job Compatibility Match",
            value=f"{st.session_state.jd_analysis.get('match_score', 50)}%"
        )
    st.sidebar.divider()
    
    if st.sidebar.button("Restart Session"):
        st.session_state.step = "setup"
        st.session_state.candidate_profile = None
        st.session_state.resume_text = ""
        st.session_state.jd_analysis = None
        st.session_state.manager = None
        st.session_state.active_question = None
        st.session_state.evaluation_report = None
        st.session_state.pdf_path = None
        st.session_state.current_user_answer = ""
        st.rerun()

# ----------------- STEP 1: SETUP -----------------
if st.session_state.step == "setup":
    st.title("🎯 AI Multi-Agent Interview Panel Simulator")
    st.subheader("Upload your resume, input the job description, and practice with an AI panel.")

    # Two Column Layout for inputs
    col1, col2 = st.columns([1, 1], gap="large")
    
    with col1:
        st.markdown("### 1. Upload Resume")
        uploaded_file = st.file_uploader("Upload your resume (PDF only)", type=["pdf"])
        
        # Options
        st.markdown("### 3. Panel Settings")
        question_count = st.slider("Interview Length (Questions)", min_value=3, max_value=7, value=5)
        difficulty = st.selectbox("Interview Difficulty", ["Entry-Level", "Mid-Level", "Senior-Level"])
        
    with col2:
        st.markdown("### 2. Job Description")
        st.session_state.job_desc = st.text_area(
            "Paste the job description or role requirements here...",
            height=300,
            placeholder="Requirements: Experience with Python, SQL databases. Good communication skills..."
        )

    st.divider()
    
    # Start button
    if st.button("Start Compatibility Analysis"):
        if not uploaded_file:
            st.error("Please upload a resume first.")
        elif not st.session_state.job_desc.strip():
            st.error("Please provide a job description.")
        else:
            with st.spinner("Analyzing resume and running compatibility match..."):
                # Save uploaded file temporarily
                os.makedirs(RESUMES_DIR, exist_ok=True)
                temp_pdf_path = os.path.join(RESUMES_DIR, uploaded_file.name)
                with open(temp_pdf_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                # Parse Text
                parser = ResumeParser()
                resume_text = parser.extract_text(temp_pdf_path)
                st.session_state.resume_text = resume_text

                # Extract Profile details using Ollama Qwen
                extractor = ResumeExtractor()
                profile = extractor.extract(resume_text)
                st.session_state.candidate_profile = profile
                
                st.session_state.candidate_name = profile.name or "Candidate"
                st.session_state.candidate_email = profile.email or ""

                # Save parsed JSON profile
                ProfileManager().save(profile, "active_profile")

                # Perform compatibility analysis against JD
                matcher = JDMatcher()
                analysis = matcher.analyze_fit(profile.model_dump(), st.session_state.job_desc)
                st.session_state.jd_analysis = analysis

                # Initialize interview manager
                manager = InterviewManager(total_questions=question_count)
                # Seed the RAG matching questions
                manager.initialize_interview(
                    skills=profile.skills,
                    job_description=st.session_state.job_desc
                )
                st.session_state.manager = manager
                
                # Fetch first question (Turn 0 - David Lead)
                first_turn = manager.get_next_question(
                    last_user_answer="",
                    candidate_profile=profile.model_dump(),
                    job_description=st.session_state.job_desc
                )
                st.session_state.active_question = first_turn
                
                # Transition to matching step
                st.session_state.step = "matching"
                st.rerun()

# ----------------- STEP 1.5: MATCHING DISPLAY -----------------
elif st.session_state.step == "matching":
    st.title("📊 Resume & Job Description Compatibility Match")
    analysis = st.session_state.jd_analysis
    
    col1, col2 = st.columns([1, 2], gap="large")
    
    with col1:
        st.markdown(f"""
        <div class="metric-card" style="margin-top: 20px;">
            <div class="metric-value">{analysis.get('match_score')}%</div>
            <div class="metric-label">JD Compatibility Match</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(" ")
        st.markdown("### Recruiter Summary")
        st.info(analysis.get('analysis_summary', 'Compatibility matching completed successfully.'))
        
    with col2:
        sc1, sc2 = st.columns(2)
        with sc1:
            st.markdown("#### ✅ Matching Keywords/Skills")
            for skill in analysis.get('matching_skills', []):
                st.success(skill)
            if not analysis.get('matching_skills'):
                st.write("No direct matching keywords found.")
                
        with sc2:
            st.markdown("#### ⚠️ Missing/Gap Skills")
            for skill in analysis.get('missing_skills', []):
                st.error(skill)
            if not analysis.get('missing_skills'):
                st.write("No explicit skill gaps identified!")

    st.divider()
    
    st.markdown("<p style='text-align: center; color: #94A3B8;'>You are now ready to meet the interview panel. They will test you on both your strengths and identified gaps.</p>", unsafe_allow_html=True)
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1])
    with col_btn2:
        if st.button("Proceed to Interview Panel Workspace ➔", use_container_width=True):
            st.session_state.step = "interview"
            st.rerun()

# ----------------- STEP 2: LIVE INTERVIEW -----------------
elif st.session_state.step == "interview":
    st.title("💼 Live Interview Panel Workspace")
    
    # Fetch coordinator & progress metrics
    manager = st.session_state.manager
    curr_idx = manager.current_index  # represents next question index
    total_q = manager.total_questions
    
    # Progress Bar
    progress_percentage = min(1.0, float(curr_idx - 1) / float(total_q))
    st.progress(progress_percentage, text=f"Question {curr_idx - 1} of {total_q} Completed")

    st.markdown("### Interview Transcript")
    
    # Display Transcript in a chat-like format
    chat_container = st.container(height=450)
    with chat_container:
        for turn in manager.transcript:
            speaker = turn.get("speaker")
            text = turn.get("text")
            role = turn.get("role", "Interviewer")
            
            if speaker == "Candidate":
                st.markdown(f"""
                <div class="chat-bubble-user">
                    <div class="speaker-tag speaker-tag-candidate">
                        <span>Candidate</span> 👤
                    </div>
                    <div>{text}</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                avatar = "👨‍💼" if speaker == "David" else "💻" if speaker == "Alex" else "👩‍💼"
                class_name = f"speaker-tag-{speaker.lower()}"
                
                st.markdown(f"""
                <div class="chat-bubble-agent">
                    <div class="speaker-tag {class_name}">
                        <span>{avatar} {speaker} ({role})</span>
                    </div>
                    <div>{text}</div>
                </div>
                """, unsafe_allow_html=True)
                
    st.divider()

    # User Input box
    if not manager.is_completed:
        active_speaker = manager.coordinator.get_active_agent(curr_idx - 1).name
        st.markdown(f"**Your Answer to {active_speaker}:**")
        
        # Capture input
        user_answer = st.text_area("Type your response here...", height=120, key="live_user_answer")
        
        if st.button("Submit Response"):
            if not user_answer.strip():
                st.warning("Please type an answer before submitting.")
            else:
                with st.spinner("Processing panel turn..."):
                    # Generate next question / panel response
                    next_turn = manager.get_next_question(
                        last_user_answer=user_answer,
                        candidate_profile=st.session_state.candidate_profile.model_dump(),
                        job_description=st.session_state.job_desc
                    )
                    st.session_state.active_question = next_turn
                    # Trigger rerun to show updated chat history
                    st.rerun()
    else:
        # Wrap-up turn is complete, proceed to evaluation
        st.success("All questions completed! The panel has completed the interview.")
        if st.button("Proceed to Evaluation"):
            st.session_state.step = "evaluating"
            st.rerun()

# ----------------- STEP 3: EVALUATING -----------------
elif st.session_state.step == "evaluating":
    st.title("📊 AI Panel Evaluation Dashboard")
    st.subheader("The panel members are reviewing your answers...")
    
    with st.spinner("Analyzing responses and compiling evaluation report (takes ~15-30 seconds)..."):
        # Run AI Evaluation
        evaluator = InterviewEvaluator()
        report = evaluator.evaluate(
            candidate_profile=st.session_state.candidate_profile.model_dump(),
            job_description=st.session_state.job_desc,
            transcript=st.session_state.manager.transcript
        )
        st.session_state.evaluation_report = report
        
        # Generate PDF Report
        pdf_gen = PDFReportGenerator()
        pdf_path = pdf_gen.generate(
            candidate_name=st.session_state.candidate_name,
            candidate_email=st.session_state.candidate_email,
            evaluation_report=report
        )
        st.session_state.pdf_path = pdf_path
        
        st.session_state.step = "report"
        st.rerun()

# ----------------- STEP 4: REPORT DASHBOARD -----------------
elif st.session_state.step == "report":
    st.title("📊 Evaluation & Feedback Dashboard")
    st.subheader(f"Mock Interview Results for {st.session_state.candidate_name}")
    
    report = st.session_state.evaluation_report
    
    # 1. Summary Metrics
    m1, m2, m3, m4 = st.columns(4)
    
    with m1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{report.get('overall_score')}/10</div>
            <div class="metric-label">Overall Score</div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: #10B981;">{report.get('recommendation')}</div>
            <div class="metric-label">Recommendation</div>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        tech_score = report.get("category_scores", {}).get("technical_depth", 0)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: #38BDF8;">{tech_score}/10</div>
            <div class="metric-label">Technical Depth</div>
        </div>
        """, unsafe_allow_html=True)
    with m4:
        comm_score = report.get("category_scores", {}).get("communication_skills", 0)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: #F59E0B;">{comm_score}/10</div>
            <div class="metric-label">Communication</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.divider()
    
    # 2. PDF Download
    if st.session_state.pdf_path and os.path.exists(st.session_state.pdf_path):
        with open(st.session_state.pdf_path, "rb") as f:
            pdf_bytes = f.read()
            st.download_button(
                label="📥 Download Detailed PDF Evaluation Report",
                data=pdf_bytes,
                file_name=os.path.basename(st.session_state.pdf_path),
                mime="application/pdf"
            )
            
    st.divider()
    
    # 3. Strengths vs Gaps
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🌟 Key Strengths")
        for strength in report.get("strengths", []):
            st.markdown(f"- **{strength}**")
            
    with col2:
        st.markdown("### ⚠️ Areas for Improvement")
        for improvement in report.get("improvements", []):
            st.markdown(f"- {improvement}")
            
    st.divider()
    
    # 4. Detailed Q&A Feedback
    st.markdown("### 📝 Detailed Q&A Feedback")
    for q_feedback in report.get("detailed_feedback", []):
        q_num = q_feedback.get("question_number", 1)
        interviewer = q_feedback.get("interviewer", "Interviewer")
        question = q_feedback.get("question", "N/A")
        answer = q_feedback.get("answer", "N/A")
        q_score = q_feedback.get("score", 0)
        feedback = q_feedback.get("feedback", "N/A")
        
        with st.expander(f"Question {q_num} (Score: {q_score}/10 - Asked by {interviewer})"):
            st.markdown(f"**Question:** *{question}*")
            st.markdown(f"**Your Answer:** *{answer}*")
            st.info(f"**Panel Feedback:** {feedback}")