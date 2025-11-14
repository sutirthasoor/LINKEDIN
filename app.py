import utils.http_session
import utils.transport
import utils.session
from flask import Flask, request, jsonify, render_template, send_file, session
from flask_cors import CORS
from real_scraper import RealLinkedInScraper
import pandas as pd
import json
import os
import time
from datetime import datetime
import io
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
CORS(app)

# Store active scraping sessions and credentials
active_sessions = {}
user_credentials = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.json
        email = data.get('email', '').strip()
        password = data.get('password', '').strip()
        
        if not email or not password:
            return jsonify({
                'success': False,
                'error': 'Email and password are required'
            }), 400
        
        # Store credentials in session
        session['linkedin_email'] = email
        session['linkedin_password'] = password
        session['logged_in'] = True
        
        # Test credentials by attempting to create a scraper instance
        try:
            scraper = RealLinkedInScraper()
            login_success = scraper.test_credentials(email, password)
            scraper.close()
            
            if login_success:
                return jsonify({
                    'success': True,
                    'message': 'Login successful!'
                })
            else:
                session.clear()
                return jsonify({
                    'success': False,
                    'error': 'Invalid LinkedIn credentials'
                }), 401
                
        except Exception as e:
            session.clear()
            return jsonify({
                'success': False,
                'error': f'Login test failed: {str(e)}'
            }), 401
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/scrape', methods=['POST'])
def scrape_linkedin():
    # Check if user is logged in
    if not session.get('logged_in'):
        return jsonify({
            'success': False,
            'error': 'Please login with your LinkedIn credentials first'
        }), 401
    
    session_id = request.json.get('sessionId', str(time.time()))
    
    try:
        data = request.json
        job_title = data.get('jobTitle', '').strip()
        location = data.get('location', '').strip()
        industry = data.get('industry', '')
        num_leads = int(data.get('numLeads', 25))
        start_page = int(data.get('startPage', 1))
        
        if not job_title or not location:
            return jsonify({
                'success': False,
                'error': 'Job Title and Location are required'
            }), 400
        
        print(f"🎯 Starting REAL scraping session {session_id}")
        print(f"📝 Criteria: {job_title} in {location}, {num_leads} leads")
        
        # Get credentials from session
        email = session.get('linkedin_email')
        password = session.get('linkedin_password')
        
        # Initialize scraper with UI credentials
        scraper = RealLinkedInScraper()
        active_sessions[session_id] = scraper
        
        # Perform ACTUAL scraping with UI credentials
        leads = scraper.scrape_linkedin_leads(
            job_title=job_title,
            location=location,
            industry=industry,
            max_results=num_leads,
            start_page=start_page,
            email=email,
            password=password
        )
        
        # Close scraper
        scraper.close()
        if session_id in active_sessions:
            del active_sessions[session_id]
        
        return jsonify({
            'success': True,
            'leads': leads,
            'count': len(leads),
            'sessionId': session_id,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        # Clean up on error
        if session_id in active_sessions:
            active_sessions[session_id].close()
            del active_sessions[session_id]
        
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/export', methods=['POST'])
def export_leads():
    try:
        data = request.json
        leads = data.get('leads', [])
        
        if not leads:
            return jsonify({
                'success': False,
                'error': 'No leads to export'
            }), 400
        
        # Create DataFrame
        df = pd.DataFrame(leads)
        
        # Create CSV in memory
        output = io.BytesIO()
        df.to_csv(output, index=False, encoding='utf-8')
        output.seek(0)
        
        filename = f"linkedin_leads_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        return send_file(
            output,
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/status/<session_id>')
def get_status(session_id):
    """Check scraping status"""
    return jsonify({
        'active': session_id in active_sessions,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/cancel/<session_id>', methods=['POST'])
def cancel_scraping(session_id):
    """Cancel ongoing scraping session"""
    if session_id in active_sessions:
        active_sessions[session_id].close()
        del active_sessions[session_id]
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'error': 'Session not found'})

@app.route('/logout', methods=['POST'])
def logout():
    """Clear user session"""
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})

@app.route('/check-auth')
def check_auth():
    """Check if user is authenticated"""
    return jsonify({
        'authenticated': session.get('logged_in', False),
        'email': session.get('linkedin_email', '')
    })

if __name__ == '__main__':
    print("🚀 Starting REAL LinkedIn Scraper Server with UI Login...")
    app.run(debug=True, port=5000, host='0.0.0.0')