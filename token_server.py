from flask import Flask, jsonify
from flask_cors import CORS
from twilio.jwt.client import ClientCapabilityToken
import os
from dotenv import load_dotenv
import logging

# Set up logging
logging.basicConfig(level=logging.DEBUG)

load_dotenv()
app = Flask(__name__)
CORS(app, resources={r"/token": {"origins": "http://localhost:8000"}})  # Allow CORS for /token from localhost:8000

@app.route('/token')
def generate_token():
    try:
        account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        twiml_app_sid = 'AP434b69cd19c18f692663623dcb163399'  # DebtCollectionClient SID
        if not all([account_sid, auth_token, twiml_app_sid]):
            logging.error("Missing environment variables")
            return jsonify({'error': 'Missing configuration'}), 500
        capability = ClientCapabilityToken(account_sid, auth_token)
        capability.allow_client_incoming('agent')
        capability.allow_client_outgoing(twiml_app_sid)
        token = capability.to_jwt()
        logging.debug(f"Generated token: {token}")
        return jsonify({'token': token})
    except Exception as e:
        logging.error(f"Error generating token: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)