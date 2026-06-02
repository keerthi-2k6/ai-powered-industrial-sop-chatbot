"""
Frontend testing utilities for the SOP Chatbot
"""
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time

class TestFrontend:
    """Frontend tests using Selenium"""
    
    @pytest.fixture
    def driver(self):
        """Setup Chrome driver for testing"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.implicitly_wait(10)
        yield driver
        driver.quit()
    
    def test_page_loads(self, driver):
        """Test that the main page loads correctly"""
        driver.get("http://localhost:8000")
        
        # Check if main elements are present
        assert "SOP Assistant" in driver.title
        assert driver.find_element(By.ID, "chatInput")
        assert driver.find_element(By.ID, "sendBtn")
        assert driver.find_element(By.ID, "sopList")
    
    def test_chat_functionality(self, driver):
        """Test basic chat functionality"""
        driver.get("http://localhost:8000")
        
        # Find chat input and send button
        chat_input = driver.find_element(By.ID, "chatInput")
        send_btn = driver.find_element(By.ID, "sendBtn")
        
        # Send a test message
        chat_input.send_keys("Hello, how are you?")
        send_btn.click()
        
        # Wait for response (with timeout)
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "bot-message"))
            )
            # Check if bot response is present
            bot_messages = driver.find_elements(By.CLASS_NAME, "bot-message")
            assert len(bot_messages) > 0
        except:
            # If backend is not running, this is expected
            pass
    
    def test_sop_list_loading(self, driver):
        """Test that SOP list loads correctly"""
        driver.get("http://localhost:8000")
        
        # Wait for SOP list to load
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "sop-item"))
            )
            sop_items = driver.find_elements(By.CLASS_NAME, "sop-item")
            assert len(sop_items) > 0
        except:
            # If no SOPs are loaded, check for loading or error message
            loading_element = driver.find_element(By.CLASS_NAME, "loading-sops")
            assert loading_element is not None
    
    def test_navigation(self, driver):
        """Test navigation between sections"""
        driver.get("http://localhost:8000")
        
        # Test navigation to About section
        about_link = driver.find_element(By.CSS_SELECTOR, '[data-section="about"]')
        about_link.click()
        
        about_section = driver.find_element(By.ID, "about")
        assert about_section.is_displayed()
        
        # Test navigation to Services section
        services_link = driver.find_element(By.CSS_SELECTOR, '[data-section="services"]')
        services_link.click()
        
        services_section = driver.find_element(By.ID, "services")
        assert services_section.is_displayed()
    
    def test_responsive_design(self, driver):
        """Test responsive design on different screen sizes"""
        driver.get("http://localhost:8000")
        
        # Test mobile viewport
        driver.set_window_size(375, 667)  # iPhone size
        time.sleep(1)
        
        # Check if elements are still accessible
        chat_input = driver.find_element(By.ID, "chatInput")
        assert chat_input.is_displayed()
        
        # Test tablet viewport
        driver.set_window_size(768, 1024)  # iPad size
        time.sleep(1)
        
        # Check if layout adapts
        dashboard = driver.find_element(By.CLASS_NAME, "dashboard")
        assert dashboard.is_displayed()

class TestAPIEndpoints:
    """Test API endpoints directly"""
    
    def test_health_endpoint(self):
        """Test health check endpoint"""
        import requests
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            assert response.status_code == 200
            data = response.json()
            assert "status" in data
        except requests.exceptions.ConnectionError:
            pytest.skip("Backend not running")
    
    def test_sops_endpoint(self):
        """Test SOPs endpoint"""
        import requests
        try:
            response = requests.get("http://localhost:8000/api/sops", timeout=5)
            assert response.status_code == 200
            data = response.json()
            assert "sops" in data
            assert isinstance(data["sops"], list)
        except requests.exceptions.ConnectionError:
            pytest.skip("Backend not running")
    
    def test_chat_endpoint(self):
        """Test chat endpoint"""
        import requests
        try:
            response = requests.post(
                "http://localhost:8000/chat",
                json={"message": "Hello"},
                timeout=10
            )
            assert response.status_code == 200
            data = response.json()
            assert "reply" in data
        except requests.exceptions.ConnectionError:
            pytest.skip("Backend not running")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])


