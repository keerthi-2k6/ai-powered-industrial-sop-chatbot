from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import re
import os
import glob
import logging
from typing import List, Dict, Optional
from textblob import TextBlob
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

from fastapi.responses import FileResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

import tempfile

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

GREETING_PATTERNS = [
    r'\bhi+\b',
    r'\bhello\b',
    r'\bhey\b',
    r'\bgood (morning|afternoon|evening)\b',
    r'\byo\b',
    r'\bwhat\'?s up\b',
]

FAREWELL_PATTERNS = [
    r'\bbye\b',
    r'\bsee you\b',
    r'\btake care\b',
    r'\bthank you\b',
    r'\bthanks\b',
]

SOP_INTENT_PATTERNS = [
    r'\bhow do i\b',
    r'\bhow can i\b',
    r'\bwhat\s+is\s+the\s+process\s+for\b',
    r'\bprocess\s+for\b',
    r'\bprocedure\s+for\b',
    r'\bsteps\s+for\b',
]
SOP_KEYWORDS = [' process', ' procedure', ' policy', ' sop', ' guideline', ' form ']

# Download required NLTK data
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)
    logger.info("NLTK data downloaded successfully")
except Exception as e:
    logger.warning(f"Failed to download NLTK data: {e}")

# Import your actual SOP chatbot logic
from vector_store import VectorStore  

app = FastAPI()

# Allow frontend (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize the vector store with error handling
try:
    vector_store = VectorStore()
    logger.info("Vector store initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize vector store: {e}")
    vector_store = None

# Initialize NLP components with error handling
try:
    stemmer = PorterStemmer()
    stop_words = set(stopwords.words('english'))
    logger.info("NLP components initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize NLP components: {e}")
    stemmer = None
    stop_words = set()

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def read_root():
    return FileResponse("static/index.html")

@app.get("/health")
def health_check():
    """Health check endpoint"""
    try:
        status = {
            "status": "healthy",
            "vector_store": vector_store is not None,
            "nlp_components": stemmer is not None and len(stop_words) > 0,
            "sop_count": len(get_available_sops()) if os.path.exists("sop_docs") else 0
        }
        return status
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {"status": "unhealthy", "error": str(e)}

def get_available_sops():
    """Dynamically get all SOP files from sop_docs folder and all subfolders"""
    sop_files = glob.glob("sop_docs/**/*.txt", recursive=True)
    sops = []
    seen_ids = set()  # Track unique IDs to avoid duplicates
    
    for file_path in sop_files:
        filename = os.path.basename(file_path)
        sop_id = filename.replace('.txt', '')
        
        # Skip if we've already seen this ID (prevents duplicates)
        if sop_id in seen_ids:
            continue
        seen_ids.add(sop_id)
        
        sop_name = sop_id.replace('_', ' ').title()
        
        # Get file content for description
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                purpose_match = re.search(r'Purpose:\s*(.*?)(?=\n|$)', content, re.IGNORECASE)
                purpose = purpose_match.group(1).strip() if purpose_match else "Standard Operating Procedure"
        except:
            purpose = "Standard Operating Procedure"
        
        # Map to appropriate icons
        icon_map = {
            'leave_application': 'fas fa-umbrella-beach',
            'expense_claim': 'fas fa-money-bill-wave',
            'expense_claim_process': 'fas fa-money-bill-wave',
            'asset_allocation': 'fas fa-building',
            'asset_allocation_process': 'fas fa-building',
            'code_of_conduct': 'fas fa-scroll',
            'grievance_redressal': 'fas fa-balance-scale',
            'recruitment_process': 'fas fa-users',
            'performance_review': 'fas fa-chart-bar',
            'performance_review_process': 'fas fa-chart-bar',
            'employee_exit': 'fas fa-door-open',
            'employee_exit_process': 'fas fa-door-open',
            'work_from_home': 'fas fa-home',
            'work_from_home_policy': 'fas fa-home',
            'travel_request': 'fas fa-plane',
            'travel_request_reimbursement': 'fas fa-plane',
            'training_process': 'fas fa-graduation-cap',
            'onboarding_process': 'fas fa-bullseye',
            'employee_onboarding': 'fas fa-bullseye',
            'salary_disbursement': 'fas fa-credit-card',
            'salary_disbursement_sop': 'fas fa-credit-card',
            'health_safety': 'fas fa-hospital',
            'health_and_safety_guidelines': 'fas fa-hospital',
            'it_access_request': 'fas fa-laptop',
            'it_access_request_process': 'fas fa-laptop',
            'purchase_request': 'fas fa-shopping-cart',
            'purchase_request_process': 'fas fa-shopping-cart',
            'asset_return': 'fas fa-box',
            'asset_return_process': 'fas fa-box',
            'promotion_process': 'fas fa-arrow-up',
            'confidentiality_policy': 'fas fa-lock',
            'confidentiality_nda_policy': 'fas fa-lock',
            'attendance_policy': 'fas fa-clock',
            'fire_safety_emergency_sop': 'fas fa-fire-extinguisher',
            'incident_reporting_procedure': 'fas fa-exclamation-triangle',
            'workplace_hygiene_sop': 'fas fa-broom',
            'password_policy': 'fas fa-key',
            'email_internet_usage_policy': 'fas fa-envelope',
            'data_security_guidelines': 'fas fa-shield-alt',
            'system_backup_recovery_sop': 'fas fa-database',
            'petty_cash_sop': 'fas fa-coins',
            'visitor_management_sop': 'fas fa-id-badge',
            'office_maintenance_guidelines': 'fas fa-tools',
            'checklists_overview': 'fas fa-tasks',
            'forms_overview': 'fas fa-file-alt',
            'logs_overview': 'fas fa-list',
            'templates_overview': 'fas fa-copy',
        }
        
        sops.append({
            'id': sop_id,
            'name': sop_name,
            'filename': filename,
            'purpose': purpose,
            'icon': icon_map.get(sop_id, 'fas fa-file-alt')
        })
    
    return sorted(sops, key=lambda x: x['name'])

@app.get("/api/sops")
def get_sops():
    """Get list of available SOPs"""
    try:
        sops = get_available_sops()
        logger.info(f"Retrieved {len(sops)} SOPs")
        return {"sops": sops}
    except Exception as e:
        logger.error(f"Error retrieving SOPs: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve SOPs"
        )

def extract_key_information_nlp(text):
    """Use NLP to extract key information from SOP text"""
    # Clean the text
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Extract sections using regex
    sections = {}
    
    # Extract Purpose
    purpose_match = re.search(r'Purpose:\s*(.*?)(?=Scope|Procedure|Records|$)', text, re.IGNORECASE | re.DOTALL)
    if purpose_match:
        sections['purpose'] = purpose_match.group(1).strip()
    
    # Extract Scope
    scope_match = re.search(r'Scope:\s*(.*?)(?=Purpose|Procedure|Records|$)', text, re.IGNORECASE | re.DOTALL)
    if scope_match:
        sections['scope'] = scope_match.group(1).strip()
    
    # Extract Procedure
    procedure_match = re.search(r'Procedure:\s*(.*?)(?=Purpose|Scope|Records|$)', text, re.IGNORECASE | re.DOTALL)
    if procedure_match:
        sections['procedure'] = procedure_match.group(1).strip()
    
    # Extract Records
    records_match = re.search(r'Records:\s*(.*?)(?=Purpose|Scope|Procedure|$)', text, re.IGNORECASE | re.DOTALL)
    if records_match:
        sections['records'] = records_match.group(1).strip()
    
    return sections

def extract_steps_nlp(procedure_text):
    """Extract steps even from poorly formatted SOP paragraphs."""

    if not procedure_text:
        return []

    import re
    from nltk.tokenize import sent_tokenize

    text = procedure_text.strip()

    # 1) FIRST: Try to split by numbered patterns (1., 2., 3.)
    numbered = re.split(r'\n?\s*\d+\.\s+', text)
    numbered = [s.strip() for s in numbered if s.strip()]

    if len(numbered) > 1:
        return numbered  # SUCCESS — return all numbered steps

    # 2) SECOND: Try splitting by line breaks
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if len(lines) > 1:
        return lines  # SUCCESS — return all lines as steps

    # 3) THIRD: Split using NLP sentence tokenizer
    sentences = [s.strip() for s in sent_tokenize(text) if len(s.strip()) > 5]

    # If sentences are too few, fallback to manual split
    if len(sentences) < 3:
        manual = re.split(r'[.;]\s+', text)
        manual = [m.strip() for m in manual if len(m.strip()) > 5]
        return manual

    return sentences

def summarize_with_nlp(text, max_sentences=3):
    """Summarize text using NLP techniques"""
    if not text or len(text) < 50:
        return text
    
    # Tokenize into sentences
    sentences = sent_tokenize(text)
    
    if len(sentences) <= max_sentences:
        return text
    
    # Simple extractive summarization - take first few sentences
    summary_sentences = sentences[:max_sentences]
    return ' '.join(summary_sentences)

def format_step_by_step_response_nlp(results, user_message):
    """Format SOP search results with natural conversational responses"""
    if not results or len(results) == 0:
        return "Sorry, I couldn't find this in the SOP. Can you rephrase?"

    # Process the main result
    main_result = results[0]
    text = main_result['text']
    source_path = main_result.get('meta', {}).get('source', '') if isinstance(main_result, dict) else ''
    sop_title = os.path.splitext(os.path.basename(source_path))[0].replace('_', ' ').title() if source_path else "this process"
    intro_phrase = f"Here's the process for {sop_title.lower()}:" if sop_title != "this process" else "Here's what I found in the SOP:"
    
    # Use NLP to extract structured information
    sections = extract_key_information_nlp(text)
    
    # Build natural conversational response
    response_parts = []
    
    # Start with a natural introduction
    response_parts.append(intro_phrase)
    response_parts.append("")
    
    # Add purpose if found (summarized naturally)
    if 'purpose' in sections and sections['purpose']:
        purpose = summarize_with_nlp(sections['purpose'], 1)
        purpose = purpose.strip()
        if purpose:
            response_parts.append(f"This process is designed to {purpose.lower()}")
    
    # Add scope if found (summarized naturally)
    if 'scope' in sections and sections['scope']:
        scope = summarize_with_nlp(sections['scope'], 1)
        scope = scope.strip()
        if scope:
            response_parts.append(f"It applies to {scope.lower()}")
    
    response_parts.append("")
    
    # Add step-by-step procedure using NLP
    if 'procedure' in sections and sections['procedure']:
        steps = extract_steps_nlp(sections['procedure'])
        
        if steps:
            response_parts.append("These are the steps you need to follow:")
            response_parts.append("")
            
            for i, step in enumerate(steps, 1):
                # Clean and format each step naturally
                step = step.strip()
                if step and not step.endswith(':'):
                    # Remove trailing periods and make it conversational
                    step = step.rstrip('.')
                    response_parts.append(f"{i}. {step}")
        else:
            # Fallback to original procedure if NLP extraction fails
            procedure = summarize_with_nlp(sections['procedure'], 3)
            response_parts.append("Here's what you need to do:")
            response_parts.append("")
            response_parts.append(procedure)
    
    # Add records if found (naturally)
    if 'records' in sections and sections['records']:
        records = sections['records'].replace('\n', ', ').strip()
        if records:
            response_parts.append("")
            response_parts.append("You'll need to maintain these records: " + records)
    
    return "\n".join(response_parts)

def is_greeting_message(message: str) -> bool:
    lowered = message.lower()
    return any(re.search(pattern, lowered) for pattern in GREETING_PATTERNS)

def is_farewell_message(message: str) -> bool:
    lowered = message.lower()
    return any(re.search(pattern, lowered) for pattern in FAREWELL_PATTERNS)

def has_sop_intent(message: str) -> bool:
    lowered = message.lower()
    if any(re.search(pattern, lowered) for pattern in SOP_INTENT_PATTERNS):
        return True
    return any(keyword in lowered for keyword in SOP_KEYWORDS)

def build_general_response() -> str:
    sops = get_available_sops()
    top_examples = ", ".join(sop['name'] for sop in sops[:5]) if sops else "leave application, expense claim, asset return"
    return (
        "I can help with company SOPs and step-by-step processes. "
        "Try asking things like \"How do I apply for leave?\" or \"What is the process for expense claims?\" "
        f"Some SOPs I know: {top_examples}."
    )

def filter_valid_results(results: List[Dict]) -> List[Dict]:
    """Drop placeholder entries returned by the vector store."""
    valid = []
    for result in results:
        if not isinstance(result, dict):
            continue
        if not result.get('text'):
            continue
        meta_source = result.get('meta', {}).get('source', '')
        if meta_source == 'error':
            continue
        valid.append(result)
    return valid

@app.post("/chat")
def chat(req: ChatRequest):
    """Handle chat requests with enhanced error handling"""
    try:
        user_message = req.message.strip()
        
        if not user_message:
            return {"reply": "Please enter a message to get assistance."}
        
        logger.info(f"Processing chat request: {user_message[:50]}...")

        if is_greeting_message(user_message):
            return {"reply": "Hello! I'm your SOP Assistant. How can I help you today?"}

        if is_farewell_message(user_message):
            return {"reply": "Goodbye! Feel free to ask about any SOP whenever you need help."}

        if not has_sop_intent(user_message):
            return {"reply": build_general_response()}

        # Check if vector store is available
        if vector_store is None or not vector_store.is_ready():
            return {"reply": "❌ Vector store not available. Please ensure the system is properly initialized."}

        # Query the vector store
        results = filter_valid_results(vector_store.query(user_message, topk=5))
        best_result = find_best_sop(results, user_message)
        if not best_result:
            return {"reply": "Sorry, I couldn't find this in the SOP. Can you rephrase?"}

        reply = format_step_by_step_response_nlp([best_result], user_message)

        logger.info("Chat response generated successfully")
        return {"reply": reply}
        
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        return {"reply": "❌ Sorry, I encountered an error processing your request. Please try again or contact support."}

def find_best_sop(results, user_message):
    """Find the best matching SOP with strict file differentiation"""
    user_lower = user_message.lower()
    user_words = set(user_lower.replace('?', '').replace('process', '').split())
    
    # Keyword mappings for common questions
    keyword_map = {
        'exit': ['employee_exit', 'exit_process'],
        'leave': ['leave_application', 'leave_policy'],
        'resign': ['employee_exit', 'exit_process'],
        'quit': ['employee_exit', 'exit_process'],
        'salary': ['salary_disbursement'],
        'expense': ['expense_claim', 'expense_claim_process'],
        'travel': ['travel_request', 'travel_request_reimbursement'],
        'asset': ['asset_allocation', 'asset_return'],
        'allocat': ['asset_allocation', 'asset_allocation_process'],
        'return': ['asset_return', 'asset_return_process'],
        'grievance': ['grievance_redressal'],
        'complaint': ['grievance_redressal'],
        'onboard': ['onboarding_process', 'employee_onboarding'],
        'join': ['onboarding_process', 'employee_onboarding'],
        'new employee': ['onboarding_process', 'employee_onboarding'],
        'work from home': ['work_from_home', 'work_from_home_policy'],
        'wfh': ['work_from_home', 'work_from_home_policy'],
        'remote': ['work_from_home', 'work_from_home_policy'],
        'purchase': ['purchase_request', 'purchase_request_process'],
        'buy': ['purchase_request', 'purchase_request_process'],
        'recruit': ['recruitment_process'],
        'hire': ['recruitment_process'],
        'performance': ['performance_review', 'performance_review_process'],
        'review': ['performance_review', 'performance_review_process'],
        'promotion': ['promotion_process'],
        'it access': ['it_access_request', 'it_access_request_process'],
        'system access': ['it_access_request', 'it_access_request_process'],
        'training': ['training_process'],
        'conduct': ['code_of_conduct'],
        'confidential': ['confidentiality_policy', 'confidentiality_nda_policy'],
        'health': ['health_safety', 'health_and_safety_guidelines'],
        'safety': ['health_safety', 'health_and_safety_guidelines', 'fire_safety_emergency_sop'],
    }
    
    # Check keyword mappings first
    for keyword, sop_ids in keyword_map.items():
        if keyword in user_lower:
            for r in results:
                source = r.get('meta', {}).get('source', '').lower()
                for sop_id in sop_ids:
                    if sop_id in source:
                        return r
    
    # Strict name matching - ensure exact SOP differentiation
    for r in results:
        source_path = r.get('meta', {}).get('source', '')
        sop_name = os.path.basename(source_path).replace('.txt', '').replace('_', ' ').lower()
        
        # Check if all significant user words appear in SOP name
        match_count = sum(1 for word in user_words if word in sop_name and len(word) > 2)
        if match_count >= 2:
            return r
    
    # Fallback to first result if available
    return results[0] if results else None


# ---------------------------------------------
# LIST ALL SOPs ENDPOINT (REQUIRED BY FRONTEND)
# ---------------------------------------------

@app.get("/list_sops")
async def list_sops():
    try:
        from vector_store import SOP_METADATA
        return {"sops": SOP_METADATA}
    except Exception as e:
        return {"error": str(e)}

# =============================================
# ASK SOP QUESTION (SUMMARY FOR SELECTED SOP)
# =============================================

class AskSOPRequest(BaseModel):
    sop_id: str

def generate_friendly_summary(sop_content: str, sop_name: str) -> str:
    """Generate a friendly conversational summary of an SOP"""
    sections = extract_key_information_nlp(sop_content)
    
    response_parts = []
    response_parts.append(f"Here's a summary of the **{sop_name}**:\n")
    
    # Purpose
    if sections.get('purpose'):
        purpose = summarize_with_nlp(sections['purpose'], 2)
        response_parts.append(f"**What it's about:** {purpose}\n")
    
    # Scope
    if sections.get('scope'):
        scope = summarize_with_nlp(sections['scope'], 1)
        response_parts.append(f"**Who it applies to:** {scope}\n")
    
    # Key Steps
    if sections.get('procedure'):
        steps = extract_steps_nlp(sections['procedure'])
        if steps:
            response_parts.append("**Steps to follow:**\n")
            for i, step in enumerate(steps[:8], 1):  # Limit to 8 steps
                step = step.strip().rstrip('.')
                if step:
                    response_parts.append(f"{i}. {step}")
            response_parts.append("")
    
    # When to use
    response_parts.append(f"**When to use:** Follow this process whenever you need to {sop_name.lower().replace('process', '').replace('policy', '').strip()}.")
    
    return "\n".join(response_parts)

@app.post("/api/ask_sop")
def ask_sop_question(req: AskSOPRequest):
    """Generate a friendly summary for a specific SOP"""
    try:
        sop_id = req.sop_id
        logger.info(f"📋 Ask SOP request for: {sop_id}")
        
        # Find the SOP
        sops = get_available_sops()
        matching_sop = next((s for s in sops if s['id'] == sop_id), None)
        
        if not matching_sop:
            return {"reply": f"Sorry, I couldn't find the SOP: {sop_id}"}
        
        # Find and read the file
        filename = matching_sop['filename']
        txt_path = None
        for root, dirs, files in os.walk("sop_docs"):
            for fname in files:
                if fname.lower() == filename.lower():
                    txt_path = os.path.join(root, fname)
                    break
            if txt_path:
                break
        
        if not txt_path or not os.path.exists(txt_path):
            return {"reply": f"Sorry, the SOP file was not found."}
        
        with open(txt_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Generate friendly summary
        summary = generate_friendly_summary(content, matching_sop['name'])
        
        return {"reply": summary}
        
    except Exception as e:
        logger.error(f"Error in ask_sop: {e}")
        return {"reply": "Sorry, I encountered an error processing your request."}


from fastapi.responses import JSONResponse, FileResponse
from fpdf import FPDF

@app.get("/api/steps/{sop_id}")
def get_sop_steps(sop_id: str):
    """
    Return the raw SOP text for a given SOP ID (reads .txt from sop_docs).
    """
    try:
        sops = get_available_sops()
        sop = next((s for s in sops if s["id"] == sop_id), None)
        if not sop:
            return JSONResponse(content={"steps": None}, status_code=404)

        # locate file (supports nested folders under sop_docs)
        txt_path = None
        for root, _, files in os.walk("sop_docs"):
            for fname in files:
                if fname.lower() == sop["filename"].lower() and fname.lower().endswith(".txt"):
                    txt_path = os.path.join(root, fname)
                    break
            if txt_path:
                break

        if not txt_path or not os.path.exists(txt_path):
            return JSONResponse(content={"steps": None}, status_code=404)

        with open(txt_path, "r", encoding="utf-8") as f:
            content = f.read()

        return {"steps": content}

    except Exception as e:
        logger.error(f"Error in get_sop_steps: {e}")
        return JSONResponse(content={"steps": f"Error reading file: {e}"}, status_code=500)

@app.get("/download_pdf/{sop_id}")
def download_pdf(sop_id: str):
    """
    Convert the matching .txt SOP file into a PDF and serve it for download.
    Matches by sop_id from the SOP metadata.
    """
    try:
        logger.info(f"📥 PDF download requested for SOP ID: {sop_id}")
        
        # Get all available SOPs from metadata
        sops = get_available_sops()
        
        # Find matching SOP by ID
        matching_sop = None
        for sop in sops:
            if sop['id'] == sop_id:
                matching_sop = sop
                break
        
        if not matching_sop:
            logger.error(f"❌ SOP ID not found: {sop_id}")
            return JSONResponse(
                content={"error": f"SOP not found: {sop_id}"}, 
                status_code=404
            )
        
        # Get the filename from SOP metadata
        filename = matching_sop['filename']
        logger.info(f"Looking for file: {filename}")
        
        # Search for the file in sop_docs directory and subdirectories
        txt_path = None
        for root, dirs, files in os.walk("sop_docs"):
            for fname in files:
                if fname.lower() == filename.lower():
                    txt_path = os.path.join(root, fname)
                    logger.info(f"✅ Found file at: {txt_path}")
                    break
            if txt_path:
                break
        
        if not txt_path or not os.path.exists(txt_path):
            logger.error(f"❌ File not found: {filename}")
            return JSONResponse(
                content={"error": f"SOP file not found: {filename}"}, 
                status_code=404
            )
        
        # Create temp folder for PDFs
        temp_dir = "temp_pdfs"
        os.makedirs(temp_dir, exist_ok=True)
        
        # Generate PDF filename
        pdf_filename = filename.replace(".txt", ".pdf")
        pdf_path = os.path.join(temp_dir, pdf_filename)
        
        # Generate PDF using FPDF
        logger.info(f"📄 Generating PDF: {pdf_filename}")
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font("Arial", size=11)
        
        # Add title
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, matching_sop['name'], ln=True, align='C')
        pdf.ln(5)
        
        # Add content
        # Add content with bold section headers
        section_headers = ['Purpose:', 'Scope:', 'Procedure:', 'Records:']

        with open(txt_path, "r", encoding="utf-8") as fh:
            for line in fh:
                try:
                    clean_line = line.rstrip()

                    # Check if line is a section header
                    is_header = any(clean_line.startswith(h) for h in section_headers)

                    if is_header:
                        pdf.set_font("Arial", style='B', size=14)
                        pdf.multi_cell(0, 10, clean_line)
                        pdf.set_font("Arial", size=11)  # Reset
                    else:
                        pdf.set_font("Arial", size=11)
                        if clean_line:
                            pdf.multi_cell(0, 6, clean_line)
                        else:
                            pdf.ln(3)

                except Exception as e:
                    logger.warning(f"Skipped line due to encoding: {e}")
                    continue

        
        # Save PDF
        pdf.output(pdf_path)
        logger.info(f"✅ PDF generated successfully: {pdf_path}")
        
        # Return as downloadable file
        return FileResponse(
            pdf_path, 
            filename=pdf_filename,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={pdf_filename}"}
        )
    
    except Exception as e:
        logger.error(f"❌ PDF generation failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return JSONResponse(
            content={"error": f"PDF generation failed: {str(e)}"}, 
            status_code=500
        )

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
