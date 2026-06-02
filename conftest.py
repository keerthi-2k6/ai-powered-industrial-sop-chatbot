"""
Pytest configuration and fixtures for the SOP Chatbot tests
"""
import pytest
import tempfile
import shutil
import os
from unittest.mock import patch, MagicMock

@pytest.fixture(scope="session")
def temp_sop_docs():
    """Create temporary SOP documents for testing"""
    temp_dir = tempfile.mkdtemp()
    sop_dir = os.path.join(temp_dir, "sop_docs")
    os.makedirs(sop_dir, exist_ok=True)
    
    # Create sample SOP files
    sample_sops = {
        "leave_application.txt": """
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
""",
        "expense_claim.txt": """
Expense Claim Process
Purpose: To reimburse employee expenses
Scope: All employees
Procedure:
1. Submit claim with receipts
2. Manager verifies
3. Finance approves and reimburses
Records:
- Expense claim forms
- Approval logs
"""
    }
    
    for filename, content in sample_sops.items():
        with open(os.path.join(sop_dir, filename), "w", encoding="utf-8") as f:
            f.write(content)
    
    yield sop_dir
    
    # Cleanup
    shutil.rmtree(temp_dir)

@pytest.fixture
def mock_vector_store():
    """Mock vector store for testing"""
    mock_store = MagicMock()
    mock_store.query.return_value = [
        {
            "text": "Leave Application Process\nPurpose: To standardize leave requests\nScope: All employees\nProcedure:\n1. Employee submits form\n2. Manager approves\n3. HR updates balance",
            "meta": {"source": "leave_application.txt", "chunk": 0},
            "score": 0.95
        }
    ]
    return mock_store

@pytest.fixture
def sample_sop_text():
    """Sample SOP text for testing"""
    return """
Leave Application Process
Purpose: To standardize leave requests and ensure proper documentation
Scope: All employees including full-time, part-time, and contract workers
Procedure:
1. Employee submits leave application form
2. Manager reviews and approves
3. HR updates leave balance
4. Confirmation sent to employee
Records:
- Leave application forms
- Manager approval logs
- HR balance updates
- Employee confirmations
"""

@pytest.fixture(autouse=True)
def setup_test_environment():
    """Setup test environment before each test"""
    # Ensure we're in a clean state
    yield
    # Cleanup after each test
    pass


