# 🤖 AI Interview Agent

An intelligent interview agent that asks questions and evaluates candidate responses using AI. Built for Rooman's AI Challenge - Category 1: People & HR.

## 🎯 Features

- **AI-Powered Question Generation**: Dynamic interview questions tailored to specific roles
- **Smart Evaluation**: Multi-dimensional scoring (Technical, Communication, Cultural Fit)
- **Contextual Awareness**: Questions adapt based on previous responses
- **Interview History**: Track and review past interviews
- **Professional UI**: Clean, intuitive Streamlit interface
- **Vector Database**: ChromaDB stores question knowledge base
- **Structured Output**: Pydantic models ensure consistent evaluations

## 🛠️ Technology Stack

| Component | Technology |
|-----------|-----------|
| **AI Model** | OpenAI GPT-4o-mini |
| **Framework** | LangChain |
| **Vector DB** | ChromaDB |
| **UI** | Streamlit |
| **Database** | SQLite (SQLAlchemy) |
| **Output Parsing** | Pydantic |

## 📋 Prerequisites

- Python 3.8+
- OpenAI API Key ([Get one here](https://platform.openai.com/api-keys))

## 🚀 Quick Start

### 1. Clone or Download

```bash
cd "Ai_interview Agent"
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API Key

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```
OPENAI_API_KEY=sk-proj-your-actual-key-here
```

### 4. Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📖 Usage Guide

### Conducting an Interview

1. **Start Interview**
   - Select the job role (Software Engineer, Data Scientist, etc.)
   - Enter candidate's name
   - Click "START INTERVIEW"

2. **Interview Process**
   - AI generates contextual questions (5 questions total)
   - Enter or paste candidate's response
   - Click "EVALUATE ANSWER" for instant AI feedback
   - View scores for Technical, Communication, and Cultural Fit

3. **Final Evaluation**
   - After 5 questions, view overall scores
   - Get hiring recommendation (STRONG_HIRE, HIRE, MAYBE, NO_HIRE)
   - Save results to database

### Viewing History

- Navigate to "Interview History" tab
- See all past interviews with scores and recommendations
- Filter and review candidate evaluations

## 🎓 Evaluation Criteria

The AI evaluates candidates on three dimensions:

1. **Technical Competency** (0-10)
   - Correctness and accuracy
   - Depth of knowledge
   - Problem-solving approach

2. **Communication Skills** (0-10)
   - Clarity of expression
   - Structure and organization
   - Articulation

3. **Cultural Fit** (0-10)
   - Collaboration mindset
   - Problem-solving approach
   - Alignment with best practices

## 📊 Recommendation System

| Overall Score | Recommendation |
|--------------|----------------|
| 8.5 - 10.0   | 🟢 STRONG_HIRE |
| 7.0 - 8.4    | 🟡 HIRE        |
| 5.5 - 6.9    | 🟠 MAYBE       |
| 0.0 - 5.4    | 🔴 NO_HIRE     |

## 🗂️ Project Structure

```
Ai_interview Agent/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .env                  # Your API keys (create this)
├── README.md             # This file
├── interviews.db         # SQLite database (auto-created)
└── chroma_db/           # Vector database (auto-created)
```

## 🔧 Advanced Configuration

### Using Different AI Models

The app uses OpenAI GPT-4o-mini by default. To switch models, edit `app.py`:

```python
# In get_llm() function
return ChatOpenAI(model="gpt-4", temperature=0.7, api_key=api_key)
```

Available models:
- `gpt-4o-mini` (default, cost-effective)
- `gpt-4o` (more powerful)
- `gpt-4` (advanced reasoning)

### Customizing Interview Length

Change the number of questions by modifying line in `app.py`:

```python
if st.session_state.interview['qnum'] < 5:  # Change 5 to desired number
```

## 🐛 Troubleshooting

### API Key Not Found
```
⚠️ OPENAI_API_KEY not found in .env file!
```
**Solution**: Create `.env` file with your OpenAI API key

### Module Import Errors
```
ModuleNotFoundError: No module named 'langchain'
```
**Solution**: Run `pip install -r requirements.txt`

### ChromaDB Initialization Issues
**Solution**: Delete `chroma_db/` folder and restart the app

## 💡 Tips for Best Results

1. **Detailed Answers**: Encourage candidates to provide comprehensive responses
2. **Multiple Runs**: Interview questions vary each time for different candidates
3. **Role-Specific**: Select the most specific role for tailored questions
4. **Review History**: Use interview history to compare candidates

## 🎯 Challenge Requirements Met

✅ **AI Model**: OpenAI GPT
✅ **Framework**: LangChain
✅ **Vector DB**: ChromaDB
✅ **UI**: Streamlit
✅ **Database**: SQLite
✅ **Category**: People & HR - Interview Agent

## 📝 Features Implemented

- ✅ AI-generated interview questions
- ✅ Multi-dimensional candidate evaluation
- ✅ Contextual question generation
- ✅ Structured output parsing
- ✅ Interview history tracking
- ✅ Professional UI with progress tracking
- ✅ Vector database for knowledge storage
- ✅ Hiring recommendations

## 🚀 Future Enhancements

- [ ] Multi-language support
- [ ] Video interview integration
- [ ] Resume parsing and pre-screening
- [ ] Email notifications
- [ ] Advanced analytics dashboard
- [ ] Custom question templates
- [ ] Integration with ATS systems

## 📄 License

This project is created for Rooman's AI Challenge.

## 👨‍💻 Author

Built with ❤️ for Rooman's AI Agent Development Challenge

---

**Need Help?** Check the Settings tab in the app for configuration status and troubleshooting.
