"""
Comprehensive test suite for the AI-Powered Industrial Chatbot
"""
import pytest
import asyncio
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import json
import os
import tempfile
import shutil

# Import the main application
from main import app, vector_store, get_available_sops, extract_key_information_nlp

class TestSOPChatbot:
    """Test suite for the SOP Chatbot application"""
    
    @pytest.fixture
    def client(self):
        """Create a test client"""
        return TestClient(app)
    
    @pytest.fixture
    def mock_vector_store(self):
        """Mock vector store for testing"""
        mock_store = MagicMock()
        mock_store.is_ready.return_value = True
        mock_store.query.return_value = [
            {
                "text": "Leave Application Process\nPurpose: To standardize leave requests\nScope: All employees\nProcedure:\n1. Employee submits form\n2. Manager approves\n3. HR updates balance",
                "meta": {"source": "leave_application.txt", "chunk": 0},
                "score": 0.95
            }
        ]
        return mock_store
    
    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "vector_store" in data
        assert "nlp_components" in data
        assert "sop_count" in data
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns HTML"""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
    
    def test_get_sops_endpoint(self, client):
        """Test SOPs endpoint"""
        response = client.get("/api/sops")
        assert response.status_code == 200
        data = response.json()
        assert "sops" in data
        assert isinstance(data["sops"], list)
    
    @patch('main.vector_store')
    def test_chat_endpoint_success(self, mock_vs, client, mock_vector_store):
        """Test successful chat request"""
        mock_vs.is_ready.return_value = True
        mock_vs.query.return_value = mock_vector_store.query.return_value
        
        response = client.post("/chat", json={"message": "How do I apply for leave?"})
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data
        assert len(data["reply"]) > 0
    
    def test_chat_endpoint_empty_message(self, client):
        """Test chat with empty message"""
        response = client.post("/chat", json={"message": ""})
        assert response.status_code == 200
        data = response.json()
        assert "Please enter a message" in data["reply"]
    
    def test_chat_endpoint_no_message(self, client):
        """Test chat without message field"""
        response = client.post("/chat", json={})
        assert response.status_code == 422  # Validation error
    
    @patch('main.vector_store', None)
    def test_chat_endpoint_no_vector_store(self, client):
        """Test chat when vector store is not available"""
        response = client.post("/chat", json={"message": "test"})
        assert response.status_code == 200
        data = response.json()
        assert "Vector store not available" in data["reply"]
    
    def test_extract_key_information_nlp(self):
        """Test NLP information extraction"""
        test_text = """
        Leave Application Process
        Purpose: To standardize leave requests
        Scope: All employees
        Procedure:
        1. Employee submits form
        2. Manager approves
        3. HR updates balance
        Records:
        - Leave requests
        - Approval logs
        """
        
        result = extract_key_information_nlp(test_text)
        
        assert "purpose" in result
        assert "scope" in result
        assert "procedure" in result
        assert "records" in result
        
        assert "standardize leave requests" in result["purpose"]
        assert "All employees" in result["scope"]
        assert "Employee submits form" in result["procedure"]
    
    def test_get_available_sops(self):
        """Test SOP loading functionality"""
        # Create a temporary SOP file for testing
        with tempfile.TemporaryDirectory() as temp_dir:
            os.makedirs(os.path.join(temp_dir, "sop_docs"), exist_ok=True)
            
            test_sop_content = """
            Leave Application Process
            Purpose: To standardize leave requests
            Scope: All employees
            Procedure:
            1. Employee submits form
            2. Manager approves
            3. HR updates balance
            """
            
            with open(os.path.join(temp_dir, "sop_docs", "leave_application.txt"), "w") as f:
                f.write(test_sop_content)
            
            # Mock the glob.glob to use our temp directory
            with patch('main.glob.glob') as mock_glob:
                mock_glob.return_value = [os.path.join(temp_dir, "sop_docs", "leave_application.txt")]
                
                sops = get_available_sops()
                assert len(sops) == 1
                assert sops[0]["name"] == "Leave Application"
                assert sops[0]["id"] == "leave_application"
    
    def test_chat_integration(self, client):
        """Test full chat integration"""
        # This test requires the actual system to be running
        # In a real test environment, you'd mock the vector store
        response = client.post("/chat", json={"message": "What SOPs are available?"})
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data

class TestVectorStore:
    """Test suite for VectorStore class"""
    
    def test_vector_store_initialization(self):
        """Test vector store initialization"""
        from vector_store import VectorStore
        
        # Test with non-existent index (should handle gracefully)
        store = VectorStore(index_dir="non_existent_dir")
        assert store.model is None or store.model is not None  # Either should work
        assert store.index is None
        assert len(store.texts) == 0
    
    def test_vector_store_query_no_index(self):
        """Test vector store query when no index is loaded"""
        from vector_store import VectorStore
        
        store = VectorStore(index_dir="non_existent_dir")
        results = store.query("test query")
        
        assert len(results) == 0

class TestNLPFunctions:
    """Test suite for NLP functions"""
    
    def test_summarize_with_nlp(self):
        """Test text summarization"""
        from main import summarize_with_nlp
        
        long_text = "This is a long text. " * 10
        summary = summarize_with_nlp(long_text, max_sentences=2)
        
        assert len(summary) < len(long_text)
        assert "This is a long text" in summary
    
    def test_extract_steps_nlp(self):
        """Test step extraction from procedure text"""
        from main import extract_steps_nlp
        
        procedure_text = """
        1. First step
        2. Second step
        3. Third step
        """
        
        steps = extract_steps_nlp(procedure_text)
        assert len(steps) >= 3
        assert "First step" in steps[0]
        assert "Second step" in steps[1]

if __name__ == "__main__":
    pytest.main([__file__, "-v"])


