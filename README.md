# 🤖 AI-Powered Industrial Chatbot for Internal Operations and SOP Control

A comprehensive AI-powered chatbot system designed to help employees in industrial and production sectors quickly locate internal documents, summarize production reports, and answer inter-departmental queries using Natural Language Processing (NLP) and Large Language Models (LLMs).

## 🎯 Project Overview

This project implements an intelligent chatbot that:
- **Retrieves relevant files** using semantic search
- **Extracts key information** using advanced NLP techniques
- **Generates accurate, context-aware responses** for company procedures
- **Provides step-by-step guidance** for all Standard Operating Procedures (SOPs)

## ✨ Key Features

### 🔍 **Document Management**
- Support for multiple file formats: `.pdf`, `.docx`, `.xlsx`, `.txt`
- Automatic text parsing and preprocessing
- Vector embedding generation using sentence transformers
- FAISS-based vector database for fast semantic search

### 💬 **Intelligent Chat Interface**
- Natural language query processing
- Advanced NLP tasks: tokenization, lemmatization, POS tagging
- Greeting and farewell detection with contextual replies
- Intent-aware routing: conversational fallback vs. SOP guidance
- Real-time response generation

### 📊 **Smart Response Generation**
- Context-specific summaries from retrieved documents
- Step-by-step procedure extraction
- Structured information presentation
- Multi-format response formatting

### 🎨 **Modern Web Interface**
- Responsive design for all devices
- Real-time chat with typing indicators
- Dynamic SOP loading and categorization
- System health monitoring

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.8 or higher
- 4GB+ RAM recommended
- Modern web browser

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd sop-chatbot
   ```

2. **Create and activate virtual environment**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # Linux/macOS
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Generate sample SOPs (optional)**
   ```bash
   python generate_sop.py
   ```

5. **Build the vector index**
   ```bash
   python ingest.py --docs sop_docs
   ```

6. **Start the application**
   ```bash
   python main.py
   ```

7. **Access the application**
   - Open your browser and go to `http://localhost:8000`
   - The system will automatically load available SOPs
   - Start chatting with the AI assistant!

## 🤖 Conversation Logic Overview

The chatbot now follows a structured decision tree so responses always feel natural:

1. **Greeting detection** — inputs like “hi”, “hello”, “yo”, “good morning” trigger a friendly welcome message.
2. **Farewell detection** — phrases such as “bye” or “see you” return a short sign‑off.
3. **General conversation fallback** — if no SOP intent is detected, the bot explains how to ask for SOP help and lists a few sample procedures.
4. **SOP intent detected** — queries including *“how do I …”, “how can I …”, “what is the process for …”* (or similar phrases/keywords) run Retrieval-Augmented Generation:
   - Ensure the vector store is ready (model + FAISS index loaded).
   - Retrieve the most relevant SOP chunk.
   - Summarize the specific procedure with purpose, scope, steps, and required records.
   - If no match is found, respond with “Sorry, I couldn't find this in the SOP. Can you rephrase?”

This logic prevents the previous generic “Here’s a quick summary…” response from appearing when no SOP data exists for the request.

## 📁 Project Structure

```
sop-chatbot/
├── main.py                 # FastAPI backend application
├── vector_store.py         # Vector database management
├── ingest.py              # Document ingestion and indexing
├── generate_sop.py        # Sample SOP generation
├── sop_loader.py          # SOP file utilities
├── requirements.txt       # Python dependencies
├── test_main.py          # Backend tests
├── test_frontend.py      # Frontend tests
├── conftest.py           # Test configuration
├── static/               # Frontend files
│   ├── index.html       # Main web interface
│   ├── script.js        # Frontend JavaScript
│   ├── style.css        # Styling
│   └── images/          # Static images
├── sop_docs/            # SOP documents directory
├── index_data/          # Vector database files
│   ├── faiss.index     # FAISS index
│   ├── embeds.npy      # Embeddings
│   └── meta.json       # Metadata
└── README.md           # This file
```

## 🔧 Technical Architecture

### Backend Components
- **FastAPI**: Modern, fast web framework for building APIs
- **Sentence Transformers**: State-of-the-art sentence embeddings
- **FAISS**: Efficient similarity search and clustering
- **NLTK & spaCy**: Advanced NLP processing
- **Pydantic**: Data validation and serialization

### Frontend Components
- **HTML5**: Semantic markup structure
- **CSS3**: Modern styling with animations
- **Vanilla JavaScript**: Interactive functionality
- **Font **: Professional icons
- **Responsive Design**: Mobile-first approach

### AI/ML Pipeline
1. **Document Ingestion**: Parse and preprocess documents
2. **Embedding Generation**: Create vector representations
3. **Index Building**: Store embeddings in FAISS index
4. **Query Processing**: Convert user queries to embeddings
5. **Similarity Search**: Find relevant document chunks
6. **Response Generation**: Format and present results

## 🧪 Testing

### Run All Tests
```bash
pytest -v
```

### Run Specific Test Suites
```bash
# Backend tests
pytest test_main.py -v

# Frontend tests (requires Chrome)
pytest test_frontend.py -v

# API tests
pytest test_main.py::TestSOPChatbot::test_chat_endpoint_success -v
```

### Test Coverage
```bash
pip install pytest-cov
pytest --cov=. --cov-report=html
```

## 📚 API Documentation

### Endpoints

#### `GET /`
- **Description**: Serves the main web interface
- **Response**: HTML page

#### `GET /health`
- **Description**: System health check
- **Response**: 
  ```json
  {
    "status": "healthy",
    "vector_store": true,
    "nlp_components": true,
    "sop_count": 20
  }
  ```

#### `GET /api/sops`
- **Description**: Get list of available SOPs
- **Response**:
  ```json
  {
    "sops": [
      {
        "id": "leave_application",
        "name": "Leave Application",
        "filename": "leave_application.txt",
        "purpose": "To standardize leave requests",
        "icon": "fas fa-umbrella-beach"
      }
    ]
  }
  ```

#### `POST /chat`
- **Description**: Process chat messages
- **Request**:
  ```json
  {
    "message": "How do I apply for leave?"
  }
  ```
- **Response**:
  ```json
  {
    "reply": "🏖️ **LEAVE APPLICATION PROCESS**\n\n**PURPOSE:**\nTo standardize leave requests...\n\n**STEP-BY-STEP PROCESS:**\n1. Employee submits form\n2. Manager approves..."
  }
  ```

## 🛠️ Configuration

### Environment Variables
```bash
# Optional: Set custom model
export SENTENCE_TRANSFORMER_MODEL="all-MiniLM-L6-v2"

# Optional: Set custom port
export PORT=8000
```

### Customization Options

#### Adding New SOPs
1. Place your SOP files in the `sop_docs/` directory
2. Supported formats: `.txt`, `.docx`, `.pdf`
3. Rebuild the index: `python ingest.py --docs sop_docs --rebuild`

#### Customizing the Model
Edit `vector_store.py` to use a different sentence transformer model:
```python
model_name = 'all-mpnet-base-v2'  # Better quality, larger model
```

#### Styling Customization
Edit `static/style.css` to customize the appearance:
- Colors and themes
- Layout and spacing
- Animations and transitions

## 🚀 Deployment

### Local Development
```bash
python main.py
```

### Production Deployment

#### Using Gunicorn
```bash
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

#### Using Docker
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "main.py"]
```

#### Using Docker Compose
```yaml
version: '3.8'
services:
  sop-chatbot:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./sop_docs:/app/sop_docs
      - ./index_data:/app/index_data
```

## 🔍 Troubleshooting

### Common Issues

#### 1. Vector Store Not Loading
```bash
# Rebuild the index
python ingest.py --docs sop_docs --rebuild
```

#### 2. NLTK Data Missing
```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

#### 3. Model Download Issues
```bash
# Clear cache and reinstall
pip uninstall sentence-transformers
pip install sentence-transformers
```

#### 4. Frontend Not Loading
- Check if backend is running on port 8000
- Verify static files are in the correct directory
- Check browser console for JavaScript errors

### Performance Optimization

#### For Large Document Collections
1. **Increase chunk size** in `ingest.py`:
   ```python
   chunk_size = 800  # Default: 400
   ```

2. **Use GPU acceleration** (if available):
   ```python
   model = SentenceTransformer('all-MiniLM-L6-v2', device='cuda')
   ```

3. **Optimize FAISS index**:
   ```python
   index = faiss.IndexIVFFlat(dim, 100)  # For large datasets
   ```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Add tests for new functionality
5. Run tests: `pytest -v`
6. Commit changes: `git commit -m "Add feature"`
7. Push to branch: `git push origin feature-name`
8. Submit a pull request



## 🙏 Acknowledgments

- **Sentence Transformers**: For state-of-the-art embeddings
- **FAISS**: For efficient similarity search
- **FastAPI**: For the excellent web framework
- **NLTK & spaCy**: For advanced NLP capabilities



**Built for industrial operations and employee productivity**
