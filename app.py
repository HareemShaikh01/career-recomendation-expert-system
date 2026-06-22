# app.py - Enhanced with minimalist teal & midnight blue aesthetic

import streamlit as st
import pandas as pd
import plotly.express as px

from facts_builder import (
    build_facts,
    build_facts_from_text,
    check_missing,
    get_valid_projects_for_domain,
    calculate_skill_strength,
    get_project_coverage,
    expand_projects_with_synonyms,
    extract_projects_from_text
)

from engine import CareerRecommendationEngine

from data import (
    DOMAINS,
    SKILL_LEVELS,
    CAREER_INFO,
    PRODUCTION_RULES,
    SKILL_SCORES
)

from jobs_api import fetch_jobs

# =====================================================
# PAGE CONFIG & CUSTOM STYLING
# =====================================================

st.set_page_config(
    page_title="CS Career Advisor",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for minimalist teal/midnight blue theme
st.markdown("""
<style>
    /* Main color scheme */
    :root {
        --teal: #14b8a6;
        --teal-light: #5eead4;
        --teal-dark: #0f766e;
        --midnight: #040a1a;
        --midnight-light: #1a2a4a;
        --midnight-dark: #020512;
        --slate: #94a3b8;
        --slate-light: #cbd5e1;
    }
    
    /* Typography */
    .stApp {
        background: linear-gradient(135deg, var(--midnight-dark) 0%, var(--midnight) 100%);
    }
    
    .main-header {
        background: linear-gradient(135deg, var(--teal), var(--teal-dark));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin-bottom: 0.5rem;
    }
    
    .subheader {
        color: var(--slate-light);
        font-size: 1.1rem;
        font-weight: 400;
        margin-bottom: 2rem;
    }
    
    /* Cards and containers */
    .css-1r6slb0, .css-1y4p8pa {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(10px);
        border-radius: 1rem;
        border: 1px solid rgba(20, 184, 166, 0.2);
        padding: 1.5rem;
    }
    
    /* Metric cards */
    [data-testid="stMetricValue"] {
        color: var(--teal);
        font-size: 2rem;
        font-weight: 600;
    }
    
    [data-testid="stMetricLabel"] {
        color: var(--slate-light);
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, var(--teal), var(--teal-dark));
        color: white;
        border: none;
        border-radius: 0.5rem;
        padding: 0.75rem 2rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 20px rgba(20, 184, 166, 0.3);
    }
    
    /* Select boxes and inputs */
    .stSelectbox > div, .stTextArea > div, .stMultiSelect > div {
        background: var(--midnight-light);
        border-radius: 0.5rem;
        border: 1px solid var(--teal);
    }
    
    /* Dividers */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, var(--teal), transparent);
        margin: 2rem 0;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background-color: var(--teal);
    }
    
    /* Expanders */
    .streamlit-expanderHeader {
        background: var(--midnight-light);
        border-radius: 0.5rem;
        color: var(--teal-light);
    }
    
    /* Info/Warning/Success boxes */
    .stAlert {
        border-radius: 0.5rem;
        border-left: 4px solid var(--teal);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: var(--midnight-dark);
        border-right: 1px solid rgba(20, 184, 166, 0.1);
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: var(--slate-light);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        color: var(--slate);
        border-radius: 0;
    }
    
    .stTabs [aria-selected="true"] {
        color: var(--teal);
        border-bottom-color: var(--teal);
    }
    
    /* Code blocks */
    .stCodeBlock {
        background: var(--midnight);
        border-radius: 0.5rem;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: var(--teal-light);
        font-weight: 500;
    }
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--midnight);
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--teal);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: var(--teal-dark);
    }
</style>
""", unsafe_allow_html=True)

# =====================================================
# HEADER SECTION
# =====================================================

st.markdown('<div class="main-header">Career Compass</div>', unsafe_allow_html=True)
st.markdown('<div class="subheader">Intelligent career guidance for computer science professionals</div>', unsafe_allow_html=True)

# =====================================================
# USER INPUT SECTION
# =====================================================

with st.container():
    st.markdown("### Profile Information")
    
    col1, col2 = st.columns(2, gap="large")
    
    with col1:
        domain = st.selectbox(
            "Domain",
            DOMAINS,
            help="Select your primary area of interest"
        )
    
    with col2:
        input_mode = st.radio(
            "Project input method",
            ["Free text", "Select from list"],
            horizontal=True,
            help="Describe your projects naturally or choose from predefined options"
        )

    st.markdown("#### Technical Skills")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        python_skill = st.select_slider(
            "Python",
            options=SKILL_LEVELS,
            value=SKILL_LEVELS[1]
        )
    
    with col2:
        sql_skill = st.select_slider(
            "SQL",
            options=SKILL_LEVELS,
            value=SKILL_LEVELS[0]
        )
    
    with col3:
        java_skill = st.select_slider(
            "Java",
            options=SKILL_LEVELS,
            value=SKILL_LEVELS[0]
        )

    st.markdown("#### Project Experience")
    
    selected_projects = []
    project_text = ""
    
    if input_mode == "Free text":
        project_text = st.text_area(
            "Describe your projects",
            placeholder="Example: Built a machine learning model for sentiment analysis, developed a REST API with Django, created a chatbot using Rasa",
            height=100
        )
        
        if project_text.strip():
            extracted_preview = extract_projects_from_text(project_text)
            if extracted_preview:
                st.caption(f"Detected: {', '.join(extracted_preview)}")
    
    else:
        project_options = get_valid_projects_for_domain(domain)
        selected_projects = st.multiselect(
            "Select your projects",
            options=project_options,
            placeholder="Choose all that apply"
        )

st.markdown("---")

# =====================================================
# RECOMMENDATION BUTTON
# =====================================================

col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
with col_btn2:
    analyze_clicked = st.button("Get Recommendations", type="primary", use_container_width=True)

# =====================================================
# ANALYSIS AND RESULTS
# =====================================================

if analyze_clicked:
    
    # Build facts
    if input_mode == "Free text":
        facts = build_facts_from_text(
            domain, python_skill, sql_skill, java_skill, project_text
        )
    else:
        facts = build_facts(
            domain, python_skill, sql_skill, java_skill, selected_projects
        )
        facts["projects"] = expand_projects_with_synonyms(facts["projects"])
    
    # Validation
    warnings = check_missing(facts)
    if warnings:
        with st.container():
            st.caption("Profile optimization suggestions")
            for warning in warnings[:2]:
                st.info(warning)
    
    # Run engine
    engine = CareerRecommendationEngine()
    recommendations = engine.recommend(facts)
    
    if recommendations:
        
        # Profile strength metrics
        st.markdown("### Profile Analysis")
        
        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        
        with col_m1:
            skill_strength = calculate_skill_strength(facts)
            st.metric("Skill Strength", f"{skill_strength}%")
        
        with col_m2:
            project_coverage = get_project_coverage(facts, domain)
            st.metric("Domain Coverage", f"{project_coverage}%")
        
        with col_m3:
            st.metric("Projects Tracked", len(facts["projects"]))
        
        with col_m4:
            skills = {"Python": facts["python"], "SQL": facts["sql"], "Java": facts["java"]}
            strongest = max(skills.items(), key=lambda x: SKILL_SCORES.get(x[1], 0))
            st.metric("Peak Skill", strongest[0])
        
        st.markdown("---")
        
        # Career recommendations
        st.markdown("### Career Matches")
        
        for idx, rec in enumerate(recommendations, 1):
            
            # Determine match quality
            if rec["score"] >= 80:
                match_quality = "Excellent"
            elif rec["score"] >= 60:
                match_quality = "Strong"
            elif rec["score"] >= 40:
                match_quality = "Moderate"
            else:
                match_quality = "Developing"
            
            with st.container():
                col_title, col_score = st.columns([3, 1])
                
                with col_title:
                    st.markdown(f"**{idx}. {rec['career']}**")
                    st.caption(match_quality)
                
                with col_score:
                    st.markdown(f"### {rec['score']}%")
                    st.progress(rec["score"] / 100)
                
                # Explanation
                st.caption(rec.get('explanation', 'No explanation available')[:200])
                
                # Career details and jobs
                with st.expander(f"About {rec['career']}"):
                    desc = CAREER_INFO.get(rec['career'], "No description available.")
                    st.write(desc)
                
                with st.expander(f"Job opportunities"):
                    with st.spinner("Searching listings..."):
                        jobs = fetch_jobs(rec['career'])
                        
                        if jobs:
                            st.caption(f"{len(jobs)} positions found")
                            for job in jobs[:3]:
                                st.markdown(f"""
                                **{job['title']}**  
                                {job['company']} · {job['location'] if job['location'] else 'Location flexible'}  
                                [View →]({job['url']})
                                """)
                                if job != jobs[min(2, len(jobs)-1)]:
                                    st.divider()
                        else:
                            st.info("No active listings at this time")
                
                # Detailed advice for top recommendation
                if idx == 1:
                    advice = engine.get_detailed_advice(rec)
                    
                    col_adv1, col_adv2 = st.columns(2)
                    
                    with col_adv1:
                        st.markdown("**Strengths**")
                        if advice.get("strengths"):
                            for strength in advice["strengths"][:2]:
                                st.markdown(f"• {strength}")
                    
                    with col_adv2:
                        st.markdown("**Development areas**")
                        if rec.get("skill_gaps"):
                            for gap in rec["skill_gaps"][:2]:
                                st.markdown(f"• {gap['skill'].title()}: {gap['current']} → {gap['required']}")
                    
                    st.markdown("**Next steps**")
                    for step in advice.get("next_steps", [])[:3]:
                        st.markdown(f"• {step}")
                
                st.markdown("---")
        
        # Skill gap visualization
        if recommendations[0].get("skill_gaps"):
            st.markdown("### Skill Development")
            gap_data = []
            for gap in recommendations[0]["skill_gaps"]:
                if gap["skill"] != "projects":
                    gap_data.append({
                        "Skill": gap["skill"].upper(),
                        "Current": SKILL_SCORES.get(gap["current"], 0),
                        "Target": SKILL_SCORES.get(gap["required"], 10),
                    })
            if gap_data:
                df_gaps = pd.DataFrame(gap_data)
                fig = px.bar(
                    df_gaps, x="Skill", y=["Current", "Target"],
                    title="Current vs Target proficiency",
                    barmode="group",
                    color_discrete_sequence=["#94a3b8", "#14b8a6"]
                )
                fig.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#cbd5e1",
                    title_font_color="#5eead4"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Alternative paths
        if len(recommendations) > 1:
            with st.expander("Alternative career paths"):
                for rec in recommendations[1:]:
                    st.markdown(f"**{rec['career']}** · {rec['score']}% match")
                    st.caption(rec.get('explanation', '')[:100])
                    st.divider()
    
    else:
        st.info("Unable to generate recommendations. Please review your profile.")

# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:
    st.markdown("### About")
    
    st.markdown("""
    Career Compass uses intelligent analysis to match your skills with career opportunities.
    
    **How it works**
    
    1. Profile assessment
    2. Skill evaluation  
    3. Career matching
    4. Opportunity discovery
    
    **Scoring system**
    
    | Level | Value |
    |-------|-------|
    | Strong | 100% |
    | Medium | 50% |
    | Weak | 0% |
    
    Partial credit applies for near matches.
    """)
    
    st.divider()
    
    with st.expander("Example profile"):
        st.markdown("""
        **Domain:** AI  
        **Python:** Strong  
        **Projects:** Machine learning, NLP  
        
        → Machine Learning Engineer (excellent match)  
        → Live job listings displayed
        """)

# =====================================================
# FOOTER
# =====================================================

st.divider()
st.caption("Career Compass · Intelligent career guidance system")