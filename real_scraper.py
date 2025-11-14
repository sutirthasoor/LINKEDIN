import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium_stealth import stealth
from fp.fp import FreeProxy
from fake_useragent import UserAgent
import random
import time
import re
import json
from bs4 import BeautifulSoup
import os

class RealLinkedInScraper:
    def __init__(self):
        self.driver = None
        self.ua = UserAgent()
        self.setup_undetectable_browser()
    
    def setup_undetectable_browser(self):
        """Setup completely undetectable browser for real scraping"""
        print("🚀 Setting up undetectable browser...")
        
        options = uc.ChromeOptions()
        
        # Critical anti-detection settings
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-blink-features")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-plugins")
        
        # Random viewport size
        options.add_argument("--window-size=1920,1080")
        
        # Use rotating user agents
        user_agent = self.ua.random
        options.add_argument(f'--user-agent={user_agent}')
        
        # Proxy configuration (ESSENTIAL for real scraping)
        try:
            proxy = FreeProxy(anonym=True, country_id=['US', 'CA']).get()
            if proxy:
                options.add_argument(f'--proxy-server={proxy}')
                print(f"🔒 Using proxy: {proxy}")
        except:
            print("⚠️  No proxy available, using direct connection")
        
        # Initialize undetected Chrome
        self.driver = uc.Chrome(
            options=options,
            headless=False,  # Set to True in production
            use_subprocess=False
        )
        
        # Apply stealth configurations
        stealth(self.driver,
                languages=["en-US", "en"],
                vendor="Google Inc.", 
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
                )
        
        # Additional anti-detection
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {"userAgent": user_agent})
        
        print("✅ Browser setup complete - Ready for real scraping")
    
    def human_like_delay(self, min_seconds=2, max_seconds=5):
        """Random delays to mimic human behavior"""
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def test_credentials(self, email, password):
        """Test if LinkedIn credentials are valid"""
        try:
            self.driver.get("https://www.linkedin.com/login")
            self.human_like_delay(3, 6)
            
            # Enter email
            email_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            email_field.clear()
            self.human_like_delay(1, 2)
            email_field.send_keys(email)
            
            # Enter password
            password_field = self.driver.find_element(By.ID, "password")
            password_field.clear()
            self.human_like_delay(1, 2)
            password_field.send_keys(password)
            
            # Click login
            login_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            self.human_like_delay(1, 2)
            login_btn.click()
            
            # Wait for login to complete or fail
            time.sleep(5)
            
            # Check if login was successful
            if "feed" in self.driver.current_url or "linkedin.com/feed" in self.driver.current_url:
                print("✅ Credentials test: SUCCESS")
                return True
            else:
                # Check for error message
                error_selectors = [
                    "#error-for-password",
                    ".alert-error",
                    ".error-for-password",
                    "[data-litms-control-urn='login-error']"
                ]
                
                for selector in error_selectors:
                    try:
                        error_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if error_element.is_displayed():
                            print("❌ Credentials test: FAILED - Invalid credentials")
                            return False
                    except:
                        continue
                
                print("❌ Credentials test: FAILED - Unknown error")
                return False
                
        except Exception as e:
            print(f"❌ Credentials test error: {str(e)}")
            return False
    
    def real_linkedin_login(self, email, password):
        """Login to LinkedIn with UI credentials"""
        print("🔐 Logging into LinkedIn with provided credentials...")
        
        try:
            self.driver.get("https://www.linkedin.com/login")
            self.human_like_delay(3, 6)
            
            # Enter email
            email_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            email_field.clear()
            self.human_like_delay(1, 2)
            email_field.send_keys(email)
            
            # Enter password
            password_field = self.driver.find_element(By.ID, "password")
            password_field.clear()
            self.human_like_delay(1, 2)
            password_field.send_keys(password)
            
            # Click login
            login_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            self.human_like_delay(1, 2)
            login_btn.click()
            
            # Wait for login to complete
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.ID, "global-nav"))
            )
            
            print("✅ Successfully logged into LinkedIn with UI credentials")
            return True
            
        except Exception as e:
            print(f"❌ Login failed: {str(e)}")
            return False
    
    def search_linkedin_people(self, job_title, location, industry=None, page=1):
        """Perform REAL LinkedIn people search"""
        print(f"🔍 Searching for: {job_title} in {location}")
        
        # Build actual LinkedIn search URL
        base_url = "https://www.linkedin.com/search/results/people/"
        
        keywords = job_title.replace(' ', '%20')
        location_param = location.replace(' ', '%20')
        
        search_url = f"{base_url}?keywords={keywords}&location={location_param}&page={page}"
        
        print(f"🌐 Accessing: {search_url}")
        self.driver.get(search_url)
        self.human_like_delay(4, 8)
        
        # Check if login is required
        if "login" in self.driver.current_url:
            print("🔐 Session expired, re-login required...")
            return []
        
        return self.extract_real_search_results()
    
    def extract_real_search_results(self):
        """Extract ACTUAL LinkedIn profile data from search results"""
        profiles = []
        
        try:
            # Wait for search results to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".search-results-container"))
            )
            
            # Scroll to load more results
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            self.human_like_delay(2, 4)
            
            # Find all profile containers
            profile_containers = self.driver.find_elements(By.CSS_SELECTOR, ".reusable-search__result-container")
            
            print(f"📊 Found {len(profile_containers)} profile containers")
            
            for container in profile_containers[:10]:  # Limit to avoid detection
                try:
                    profile_data = self.extract_profile_from_container(container)
                    if profile_data and profile_data.get('name') != 'N/A':
                        profiles.append(profile_data)
                        print(f"✅ Extracted: {profile_data['name']}")
                except Exception as e:
                    print(f"❌ Error extracting profile: {str(e)}")
                    continue
                
                # Be respectful with delays
                self.human_like_delay(1, 3)
            
        except Exception as e:
            print(f"❌ Search results extraction failed: {str(e)}")
        
        return profiles
    
    def extract_profile_from_container(self, container):
        """Extract individual profile data from result container"""
        try:
            # Extract name
            name_element = container.find_element(By.CSS_SELECTOR, ".entity-result__title-text a")
            name = name_element.text.strip() if name_element else "N/A"
            profile_url = name_element.get_attribute('href') if name_element else ""
            
            # Extract job title
            job_element = container.find_element(By.CSS_SELECTOR, ".entity-result__primary-subtitle")
            job_title = job_element.text.strip() if job_element else "N/A"
            
            # Extract company
            company_element = container.find_element(By.CSS_SELECTOR, ".entity-result__secondary-subtitle")
            company = company_element.text.strip() if company_element else "N/A"
            
            # Extract location
            location_element = container.find_element(By.CSS_SELECTOR, ".entity-result__tertiary-subtitle")
            location = location_element.text.strip() if location_element else "N/A"
            
            # For contact info, we need to visit the profile
            email, phone = self.extract_contact_info_from_profile(profile_url) if profile_url else ("N/A", "N/A")
            
            return {
                'name': name,
                'jobTitle': job_title,
                'company': company,
                'location': location,
                'email': email,
                'phone': phone,
                'profileUrl': profile_url,
                'timestamp': time.time()
            }
            
        except Exception as e:
            print(f"❌ Profile extraction error: {str(e)}")
            return None
    
    def extract_contact_info_from_profile(self, profile_url):
        """Visit profile to extract contact information"""
        email = "N/A"
        phone = "N/A"
        
        if not profile_url:
            return email, phone
        
        try:
            print(f"👤 Visiting profile: {profile_url}")
            self.driver.get(profile_url)
            self.human_like_delay(3, 6)
            
            # Try to find contact info button/link
            contact_selectors = [
                "a[href*='contact-info']",
                ".pv-contact-info__contact-type",
                ".ci-",
                "button[aria-label*='contact']"
            ]
            
            for selector in contact_selectors:
                try:
                    contact_link = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    contact_link.click()
                    self.human_like_delay(2, 4)
                    break
                except:
                    continue
            
            # Extract page content for email/phone patterns
            page_source = self.driver.page_source
            
            # Email regex pattern
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, page_source)
            if emails:
                email = emails[0]  # Take first found email
            
            # Phone regex pattern
            phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
            phones = re.findall(phone_pattern, page_source)
            if phones:
                phone = phones[0]  # Take first found phone
            
        except Exception as e:
            print(f"❌ Contact info extraction failed: {str(e)}")
        
        return email, phone
    
    def scrape_linkedin_leads(self, job_title, location, industry=None, max_results=25, start_page=1, email=None, password=None):
        """Main function to scrape REAL LinkedIn leads with UI credentials"""
        print(f"🎯 Starting REAL LinkedIn scraping with UI credentials...")
        print(f"📝 Criteria: {job_title} in {location}")
        print(f"🎯 Target: {max_results} leads starting from page {start_page}")
        
        all_leads = []
        current_page = start_page
        
        try:
            # Start with login using UI credentials
            if email and password:
                if not self.real_linkedin_login(email, password):
                    print("❌ Cannot proceed without successful LinkedIn login")
                    return all_leads
            else:
                print("❌ No credentials provided")
                return all_leads
            
            while len(all_leads) < max_results:
                print(f"📄 Scraping page {current_page}...")
                
                leads = self.search_linkedin_people(
                    job_title=job_title,
                    location=location,
                    industry=industry,
                    page=current_page
                )
                
                if not leads:
                    print("❌ No more results found or hit limitations")
                    break
                
                all_leads.extend(leads)
                current_page += 1
                
                print(f"✅ Progress: {len(all_leads)}/{max_results} leads collected")
                
                # Respectful delays between pages
                if len(all_leads) < max_results:
                    self.human_like_delay(5, 10)
                
                # Safety limit
                if current_page > start_page + 5:
                    print("⚠️  Reached page limit for safety")
                    break
            
            print(f"🎉 Scraping completed! Collected {len(all_leads)} REAL leads")
            return all_leads[:max_results]
            
        except Exception as e:
            print(f"💥 Scraping error: {str(e)}")
            return all_leads
    
    def close(self):
        """Close browser"""
        if self.driver:
            self.driver.quit()
            print("🔚 Browser closed")