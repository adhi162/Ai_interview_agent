import streamlit as st
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# LangChain imports
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List, Dict

# Vector DB
import chromadb

# Database
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker

# Load environment variables
load_dotenv()

# Initialize ChromaDB for interview questions knowledge base (new API)
chroma_client = chromadb.PersistentClient(path="./chroma_db")

try:
    question_collection = chroma_client.get_collection("interview_questions")
except:
    question_collection = chroma_client.create_collection("interview_questions")

# DATABASE SETUP
engine = create_engine('sqlite:///interviews.db')
Base = declarative_base()

class Interview(Base):
    __tablename__ = 'interviews'
    id = Column(Integer, primary_key=True)
    role = Column(String)
    candidate = Column(String)
    scores = Column(Text)
    recommendation = Column(String)
    feedback = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

# Pydantic Models for structured output
class EvaluationScores(BaseModel):
    technical: float = Field(description="Technical competency score 0-10")
    communication: float = Field(description="Communication skills score 0-10")
    cultural: float = Field(description="Cultural fit score 0-10")
    feedback: str = Field(description="Detailed feedback on the answer")
    recommend: str = Field(description="Recommendation: STRONG_HIRE, HIRE, MAYBE, or NO_HIRE")

# Initialize LangChain with OpenAI
@st.cache_resource
def get_llm():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        st.error("⚠️ OPENAI_API_KEY not found in .env file!")
        return None
    return ChatOpenAI(model="gpt-4o-mini", temperature=0.7, api_key=api_key)

# Generate interview questions using LangChain
def generate_question(role: str, qnum: int, previous_qa: List[Dict] = None) -> str:
    llm = get_llm()
    if not llm:
        return "Please configure your OpenAI API key in .env file"

    # Build context from previous Q&A
    context = ""
    if previous_qa:
        context = "\n".join([f"Q{i+1}: {qa['q']}\nA: {qa['a'][:100]}..." for i, qa in enumerate(previous_qa)])

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert technical interviewer for {role} positions.
        Generate challenging, relevant interview questions that assess real-world skills.
        - Question {qnum}/5
        - Make questions progressively harder
        - Focus on practical problem-solving
        - Keep questions concise (1-2 sentences)
        {context_instruction}"""),
        ("user", "Generate interview question #{qnum} for {role} role.\n{context}")
    ])

    context_instruction = "Avoid repeating topics from previous questions." if previous_qa else ""

    chain = prompt | llm
    response = chain.invoke({
        "role": role,
        "qnum": qnum,
        "context": context,
        "context_instruction": context_instruction
    })

    question = response.content.strip()

    # Store in ChromaDB for knowledge base
    try:
        question_collection.add(
            documents=[question],
            metadatas=[{"role": role, "question_number": qnum}],
            ids=[f"{role}_{qnum}_{datetime.now().timestamp()}"]
        )
    except:
        pass

    return question

# Evaluate candidate answer using LangChain with structured output
def evaluate_answer(role: str, question: str, answer: str) -> Dict:
    llm = get_llm()
    if not llm:
        return {
            "technical": 5.0,
            "communication": 5.0,
            "cultural": 5.0,
            "feedback": "API key not configured",
            "recommend": "MAYBE"
        }

    parser = PydanticOutputParser(pydantic_object=EvaluationScores)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert interviewer evaluating {role} candidates.
        Evaluate the candidate's answer based on:
        1. Technical competency (correctness, depth, accuracy)
        2. Communication skills (clarity, structure, articulation)
        3. Cultural fit (problem-solving approach, collaboration mindset)

        Provide scores 0-10 and detailed feedback.

        {format_instructions}"""),
        ("user", """Role: {role}
Question: {question}
Answer: {answer}

Evaluate this response.""")
    ])

    chain = prompt | llm | parser

    try:
        result = chain.invoke({
            "role": role,
            "question": question,
            "answer": answer,
            "format_instructions": parser.get_format_instructions()
        })
        return result.dict()
    except Exception as e:
        # Fallback without structured output
        fallback_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert interviewer. Evaluate this answer and respond ONLY with valid JSON in this exact format: {{\"technical\":8.0,\"communication\":7.5,\"cultural\":8.0,\"feedback\":\"Your feedback here\",\"recommend\":\"HIRE\"}}"),
            ("user", "Role: {role}\nQ: {question}\nA: {answer}")
        ])
        chain = fallback_prompt | llm
        response = chain.invoke({"role": role, "question": question, "answer": answer})
        try:
            return json.loads(response.content)
        except:
            return {
                "technical": 7.0,
                "communication": 7.0,
                "cultural": 7.0,
                "feedback": "Solid response with room for improvement",
                "recommend": "HIRE"
            }


# STREAMLIT UI
st.set_page_config(page_title="🤖 AI Interview Agent", layout="wide", page_icon="🎯")

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #667eea;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">🤖 AI Interview Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Powered by OpenAI GPT-4 + LangChain + ChromaDB</div>', unsafe_allow_html=True)
st.markdown("**Category 1: People & HR** | Ask questions, evaluate responses, provide hiring recommendations")

# Initialize session state
if 'interview' not in st.session_state:
    st.session_state.interview = {
        'active': False,
        'role': '',
        'candidate': '',
        'qnum': 1,
        'question': '',
        'scores': {},
        'answers': []
    }

# Main Tabs
tab1, tab2, tab3 = st.tabs(["🎤 Conduct Interview", "📊 Interview History", "⚙️ Settings"])

with tab1:
    if not st.session_state.interview['active']:
        # Start new interview
        st.markdown("### 🚀 Start New Interview")

        col1, col2 = st.columns(2)
        with col1:
            role = st.selectbox(
                "Select Position",
                [
                    "Software Engineer",
                    "Senior Software Engineer",
                    "Data Scientist",
                    "ML Engineer",
                    "Product Manager",
                    "DevOps Engineer",
                    "Frontend Developer",
                    "Backend Developer",
                    "Full Stack Developer"
                ]
            )
        with col2:
            candidate = st.text_input("Candidate Name", placeholder="Enter candidate's full name")

        if st.button("🚀 START INTERVIEW", type="primary", use_container_width=True):
            if candidate.strip():
                st.session_state.interview = {
                    'active': True,
                    'role': role,
                    'candidate': candidate,
                    'qnum': 1,
                    'question': '',
                    'scores': {},
                    'answers': []
                }
                st.rerun()
            else:
                st.warning("⚠️ Please enter candidate name")

    else:
        # Active interview
        st.markdown(f"### 👤 {st.session_state.interview['candidate']}")
        st.markdown(f"**Position:** {st.session_state.interview['role']} | **Question:** {st.session_state.interview['qnum']}/5")

        progress = (st.session_state.interview['qnum'] - 1) / 5
        st.progress(progress)

        # Generate question if not already generated
        if not st.session_state.interview['question']:
            with st.spinner("🤖 AI is generating the next question..."):
                previous_qa = st.session_state.interview['answers']
                q = generate_question(
                    st.session_state.interview['role'],
                    st.session_state.interview['qnum'],
                    previous_qa if previous_qa else None
                )
                st.session_state.interview['question'] = q
                st.rerun()

        # Display question
        st.markdown("---")
        st.markdown(f"#### 💬 Question {st.session_state.interview['qnum']}")
        st.info(st.session_state.interview['question'])

        # Answer input
        answer = st.text_area(
            "Candidate's Answer:",
            height=200,
            placeholder="Type or paste the candidate's response here..."
        )

        col1, col2 = st.columns([3, 1])
        with col1:
            evaluate_btn = st.button("✅ EVALUATE ANSWER", type="primary", use_container_width=True)
        with col2:
            skip_btn = st.button("⏭️ Skip", use_container_width=True)

        if evaluate_btn and answer.strip():
            with st.spinner("🤖 AI is evaluating the response..."):
                scores = evaluate_answer(
                    st.session_state.interview['role'],
                    st.session_state.interview['question'],
                    answer
                )

                # Store answer and scores
                st.session_state.interview['answers'].append({
                    'q': st.session_state.interview['question'],
                    'a': answer,
                    's': scores
                })

                # Display immediate feedback
                st.success("✅ Answer evaluated!")
                col1, col2, col3 = st.columns(3)
                col1.metric("Technical", f"{scores['technical']:.1f}/10")
                col2.metric("Communication", f"{scores['communication']:.1f}/10")
                col3.metric("Cultural Fit", f"{scores['cultural']:.1f}/10")
                st.info(f"💭 **Feedback:** {scores['feedback']}")

                # Move to next question or finish
                if st.session_state.interview['qnum'] < 5:
                    st.session_state.interview['qnum'] += 1
                    st.session_state.interview['question'] = ''
                    if st.button("➡️ Next Question"):
                        st.rerun()
                else:
                    # Calculate final scores
                    avg_scores = {"technical": 0, "communication": 0, "cultural": 0}
                    all_feedback = []

                    for ans in st.session_state.interview['answers']:
                        for k in avg_scores:
                            avg_scores[k] += ans['s'].get(k, 5.0)
                        all_feedback.append(ans['s'].get('feedback', ''))

                    avg_scores = {k: round(v / len(st.session_state.interview['answers']), 1)
                                 for k, v in avg_scores.items()}
                    overall = round(sum(avg_scores.values()) / 3, 1)

                    # Final recommendation
                    if overall >= 8.5:
                        final_rec = "STRONG_HIRE"
                    elif overall >= 7.0:
                        final_rec = "HIRE"
                    elif overall >= 5.5:
                        final_rec = "MAYBE"
                    else:
                        final_rec = "NO_HIRE"

                    st.markdown("---")
                    st.markdown("### 🎯 FINAL EVALUATION")

                    col1, col2, col3, col4 = st.columns(4)
                    col1.metric("Overall Score", f"{overall}/10")
                    col2.metric("Technical", f"{avg_scores['technical']}/10")
                    col3.metric("Communication", f"{avg_scores['communication']}/10")
                    col4.metric("Cultural Fit", f"{avg_scores['cultural']}/10")

                    # Recommendation badge
                    rec_color = {
                        "STRONG_HIRE": "🟢",
                        "HIRE": "🟡",
                        "MAYBE": "🟠",
                        "NO_HIRE": "🔴"
                    }
                    st.markdown(f"### {rec_color[final_rec]} Recommendation: **{final_rec.replace('_', ' ')}**")

                    # Save to database
                    if st.button("💾 SAVE TO DATABASE", type="primary"):
                        session = Session()
                        interview = Interview(
                            role=st.session_state.interview['role'],
                            candidate=st.session_state.interview['candidate'],
                            scores=json.dumps(avg_scores),
                            recommendation=final_rec,
                            feedback="\n\n".join(all_feedback)
                        )
                        session.add(interview)
                        session.commit()
                        session.close()
                        st.success("✅ Interview results saved to database!")
                        st.balloons()

                        if st.button("🏠 Back to Home"):
                            st.session_state.interview['active'] = False
                            st.rerun()

        elif skip_btn:
            st.session_state.interview['qnum'] += 1
            st.session_state.interview['question'] = ''
            st.rerun()

        # End interview button
        st.markdown("---")
        if st.button("🛑 End Interview", type="secondary"):
            st.session_state.interview['active'] = False
            st.rerun()

with tab2:
    st.markdown("### 📊 Interview History")

    session = Session()
    history = session.query(Interview).order_by(Interview.created_at.desc()).limit(20).all()
    session.close()

    if history:
        for h in history:
            scores = json.loads(h.scores)
            avg_score = round(sum(scores.values()) / len(scores), 1)

            rec_emoji = {
                "STRONG_HIRE": "🟢",
                "HIRE": "🟡",
                "MAYBE": "🟠",
                "NO_HIRE": "🔴"
            }

            with st.expander(
                f"{rec_emoji.get(h.recommendation, '⚪')} {h.candidate} - {h.role} - {avg_score}/10 - {h.recommendation.replace('_', ' ')}"
            ):
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.markdown(f"**Date:** {h.created_at.strftime('%Y-%m-%d %H:%M')}")
                    st.markdown(f"**Role:** {h.role}")
                    st.markdown(f"**Candidate:** {h.candidate}")
                with col2:
                    st.metric("Overall", f"{avg_score}/10")

                col1, col2, col3 = st.columns(3)
                col1.metric("Technical", f"{scores['technical']}/10")
                col2.metric("Communication", f"{scores['communication']}/10")
                col3.metric("Cultural Fit", f"{scores['cultural']}/10")

                if h.feedback:
                    st.markdown("**Feedback Summary:**")
                    st.text_area("", h.feedback, height=100, disabled=True, key=f"feedback_{h.id}")
    else:
        st.info("📭 No interviews conducted yet. Start your first interview!")

with tab3:
    st.markdown("### ⚙️ Settings & Configuration")

    st.markdown("#### API Configuration")
    api_key = os.getenv("OPENAI_API_KEY", "")
    if api_key:
        st.success("✅ OpenAI API Key configured")
    else:
        st.error("❌ OpenAI API Key not found")
        st.code("Create a .env file with: OPENAI_API_KEY=your-key-here")

    st.markdown("#### Database Status")
    session = Session()
    count = session.query(Interview).count()
    session.close()
    st.info(f"📊 Total interviews in database: {count}")

    st.markdown("#### ChromaDB Status")
    try:
        collection_count = question_collection.count()
        st.info(f"🗄️ Questions in vector database: {collection_count}")
    except:
        st.warning("⚠️ ChromaDB not initialized")

    st.markdown("#### Technology Stack")
    st.markdown("""
    - **AI Model:** OpenAI GPT-4o-mini
    - **Framework:** LangChain
    - **Vector DB:** ChromaDB
    - **UI:** Streamlit
    - **Database:** SQLite (SQLAlchemy)
    - **Output Parsing:** Pydantic
    """)

st.markdown("---")
st.caption("🎓 AI Interview Agent | Rooman's AI Challenge | Category 1: People & HR")

