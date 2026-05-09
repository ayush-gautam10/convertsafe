from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.utils import secure_filename
import os
import io
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
import logging
from functools import wraps

# Import conversion libraries
from PIL import Image
import pandas as pd
from docx import Document
import xml.etree.ElementTree as ET
from xml.dom import minidom
import csv
from PyPDF2 import PdfReader

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('convertsafe.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'xml', 'html', 'json', 'csv', 'xlsx', 'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
DB_PATH = os.path.join(os.path.dirname(__file__), 'convertsafe.db')

# Create uploads folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Rate limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

# API Tiers Configuration
TIERS = {
    'free': {
        'conversions_per_day': 10,
        'conversions_per_hour': 2,
        'max_file_size': 10 * 1024 * 1024,  # 10MB
        'supported_formats': ['txt', 'json', 'csv', 'xml', 'html', 'pdf', 'docx', 'jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']
    },
    'pro': {
        'conversions_per_day': 100,
        'conversions_per_hour': 20,
        'max_file_size': 100 * 1024 * 1024,  # 100MB
        'supported_formats': list(ALLOWED_EXTENSIONS)
    },
    'premium': {
        'conversions_per_day': -1,  # Unlimited
        'conversions_per_hour': -1,  # Unlimited
        'max_file_size': 500 * 1024 * 1024,  # 500MB
        'supported_formats': list(ALLOWED_EXTENSIONS)
    }
}

def init_db():
    """Initialize SQLite database"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  api_key TEXT UNIQUE NOT NULL,
                  tier TEXT DEFAULT 'free',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  paid_until TIMESTAMP)''')
    
    # Conversions tracking
    c.execute('''CREATE TABLE IF NOT EXISTS conversions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  api_key TEXT,
                  from_format TEXT,
                  to_format TEXT,
                  file_size INTEGER,
                  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY(api_key) REFERENCES users(api_key))''')
    
    # Payments table
    c.execute('''CREATE TABLE IF NOT EXISTS payments
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  api_key TEXT,
                  amount REAL,
                  tier TEXT,
                  payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  valid_until TIMESTAMP,
                  FOREIGN KEY(api_key) REFERENCES users(api_key))''')
    
    conn.commit()
    conn.close()
    logger.info("Database initialized")

def get_api_key_from_request():
    """Extract API key from request"""
    return request.headers.get('X-API-Key') or request.args.get('api_key') or 'anonymous'

def check_usage_limit(f):
    """Decorator to check API usage limits"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = get_api_key_from_request()
        
        if api_key == 'anonymous':
            tier = 'free'
        else:
            tier = get_user_tier(api_key)
        
        tier_config = TIERS.get(tier, TIERS['free'])
        
        # Check daily limit
        if tier_config['conversions_per_day'] != -1:
            daily_count = count_conversions_since(api_key, hours=24)
            if daily_count >= tier_config['conversions_per_day']:
                return jsonify({'error': f'Daily conversion limit ({tier_config["conversions_per_day"]}) reached. Upgrade to Pro or Premium.'}), 429
        
        # Check hourly limit
        if tier_config['conversions_per_hour'] != -1:
            hourly_count = count_conversions_since(api_key, hours=1)
            if hourly_count >= tier_config['conversions_per_hour']:
                return jsonify({'error': f'Hourly conversion limit ({tier_config["conversions_per_hour"]}) reached. Try again later.'}), 429
        
        return f(*args, **kwargs)
    return decorated_function

def get_user_tier(api_key):
    """Get user tier from database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT tier, paid_until FROM users WHERE api_key = ?', (api_key,))
        result = c.fetchone()
        conn.close()
        
        if result:
            tier, paid_until = result
            if paid_until and datetime.fromisoformat(paid_until) < datetime.now():
                return 'free'  # Subscription expired
            return tier
        return 'free'
    except Exception as e:
        logger.error(f"Error getting user tier: {str(e)}")
        return 'free'

def count_conversions_since(api_key, hours=24):
    """Count conversions in last N hours"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        since = datetime.now() - timedelta(hours=hours)
        c.execute('''SELECT COUNT(*) FROM conversions 
                     WHERE api_key = ? AND timestamp > ?''',
                  (api_key, since))
        count = c.fetchone()[0]
        conn.close()
        return count
    except Exception as e:
        logger.error(f"Error counting conversions: {str(e)}")
        return 0

def log_conversion(api_key, from_format, to_format, file_size):
    """Log conversion to database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''INSERT INTO conversions (api_key, from_format, to_format, file_size)
                     VALUES (?, ?, ?, ?)''',
                  (api_key, from_format, to_format, file_size))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Error logging conversion: {str(e)}")

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_file_extension(filename):
    return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''

class FileConverter:
    """Handles file format conversions"""
    
    @staticmethod
    def extract_text_from_pdf(file_data):
        """Extract text from PDF file"""
        try:
            pdf_reader = PdfReader(io.BytesIO(file_data))
            text = ""
            for page_num, page in enumerate(pdf_reader.pages):
                text += f"--- Page {page_num + 1} ---\n"
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            logger.error(f"Error reading PDF: {str(e)}")
            raise Exception(f"Failed to read PDF: {str(e)}")
    
    @staticmethod
    def text_to_json(content):
        """Convert plain text to JSON"""
        lines = content.strip().split('\n')
        return json.dumps({"lines": lines, "count": len(lines)}, indent=2)
    
    @staticmethod
    def text_to_csv(content):
        """Convert plain text to CSV"""
        output = io.StringIO()
        writer = csv.writer(output)
        lines = content.strip().split('\n')
        for i, line in enumerate(lines, 1):
            writer.writerow([i, line])
        return output.getvalue()
    
    @staticmethod
    def text_to_xml(content):
        """Convert plain text to XML"""
        root = ET.Element('document')
        lines = content.strip().split('\n')
        for i, line in enumerate(lines, 1):
            line_elem = ET.SubElement(root, 'line')
            line_elem.set('number', str(i))
            line_elem.text = line
        
        rough_string = ET.tostring(root, encoding='unicode')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")
    
    @staticmethod
    def text_to_html(content):
        """Convert plain text to HTML"""
        lines = content.strip().split('\n')
        html_content = "<html>\n<head>\n<title>Converted Document</title>\n</head>\n<body>\n"
        for line in lines:
            if line.strip():
                html_content += f"<p>{line}</p>\n"
        html_content += "</body>\n</html>"
        return html_content
    
    @staticmethod
    def text_to_docx(content):
        """Convert plain text to DOCX"""
        doc = Document()
        lines = content.strip().split('\n')
        for line in lines:
            if line.strip():
                doc.add_paragraph(line)
        
        byte_io = io.BytesIO()
        doc.save(byte_io)
        byte_io.seek(0)
        return byte_io
    
    @staticmethod
    def csv_to_json(content):
        """Convert CSV to JSON"""
        reader = csv.DictReader(io.StringIO(content))
        data = list(reader)
        return json.dumps(data, indent=2)
    
    @staticmethod
    def csv_to_xml(content):
        """Convert CSV to XML"""
        root = ET.Element('data')
        reader = csv.DictReader(io.StringIO(content))
        
        for row in reader:
            row_elem = ET.SubElement(root, 'row')
            for key, value in row.items():
                field = ET.SubElement(row_elem, 'field')
                field.set('name', key)
                field.text = str(value)
        
        rough_string = ET.tostring(root, encoding='unicode')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")
    
    @staticmethod
    def csv_to_html(content):
        """Convert CSV to HTML table"""
        reader = csv.reader(io.StringIO(content))
        html = "<html>\n<head>\n<title>Converted CSV</title>\n<style>table { border-collapse: collapse; } th, td { border: 1px solid #ddd; padding: 8px; }</style>\n</head>\n<body>\n<table>\n"
        
        for i, row in enumerate(reader):
            if i == 0:
                html += "<thead><tr>" + "".join(f"<th>{cell}</th>" for cell in row) + "</tr></thead>\n"
            else:
                html += "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>\n"
        
        html += "</table>\n</body>\n</html>"
        return html
    
    @staticmethod
    def json_to_csv(content):
        """Convert JSON to CSV"""
        data = json.loads(content)
        
        if isinstance(data, list) and len(data) > 0:
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
            return output.getvalue()
        return ""
    
    @staticmethod
    def json_to_xml(content):
        """Convert JSON to XML"""
        data = json.loads(content)
        root = ET.Element('root')
        
        def build_xml(parent, obj):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    child = ET.SubElement(parent, key)
                    build_xml(child, value)
            elif isinstance(obj, list):
                for item in obj:
                    child = ET.SubElement(parent, 'item')
                    build_xml(child, item)
            else:
                parent.text = str(obj)
        
        build_xml(root, data)
        rough_string = ET.tostring(root, encoding='unicode')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")
    
    @staticmethod
    def json_to_html(content):
        """Convert JSON to HTML"""
        data = json.loads(content)
        html = "<html>\n<head>\n<title>Converted JSON</title>\n<style>pre { background: #f0f0f0; padding: 10px; }</style>\n</head>\n<body>\n"
        html += "<pre>" + json.dumps(data, indent=2) + "</pre>\n"
        html += "</body>\n</html>"
        return html
    
    @staticmethod
    def xml_to_json(content):
        """Convert XML to JSON"""
        root = ET.fromstring(content)
        
        def element_to_dict(element):
            result = {}
            for child in element:
                child_data = element_to_dict(child)
                if child.tag in result:
                    if not isinstance(result[child.tag], list):
                        result[child.tag] = [result[child.tag]]
                    result[child.tag].append(child_data)
                else:
                    result[child.tag] = child_data
            if element.text and element.text.strip():
                if result:
                    result['__text__'] = element.text.strip()
                else:
                    return element.text.strip()
            return result if result else (element.text or "")
        
        result = {root.tag: element_to_dict(root)}
        return json.dumps(result, indent=2)
    
    @staticmethod
    def image_convert(file_data, target_format):
        """Convert image to different format"""
        img = Image.open(io.BytesIO(file_data))
        
        if target_format.lower() in ['jpg', 'jpeg']:
            if img.mode in ('RGBA', 'LA', 'P'):
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                rgb_img.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = rgb_img
        
        output = io.BytesIO()
        save_format = 'JPEG' if target_format.lower() in ['jpg', 'jpeg'] else target_format.upper()
        img.save(output, format=save_format, quality=95)
        output.seek(0)
        return output

@app.route('/', methods=['GET'])
def index():
    """Serve the main HTML file"""
    html_path = os.path.join(os.path.dirname(__file__), 'convertsafe.html')
    try:
        with open(html_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return jsonify({'error': 'HTML file not found'}), 404

@app.route('/api/convert', methods=['POST'])
@limiter.limit("100 per day")
@check_usage_limit
def convert_file():
    """Main conversion endpoint"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        target_format = request.form.get('format', '').lower()
        api_key = get_api_key_from_request()
        tier = get_user_tier(api_key)
        tier_config = TIERS.get(tier, TIERS['free'])
        
        if not file or file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        if not target_format or target_format not in ALLOWED_EXTENSIONS:
            return jsonify({'error': 'Invalid target format'}), 400
        
        # Check file size
        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > tier_config['max_file_size']:
            return jsonify({'error': f'File too large. Maximum size for {tier} tier is {tier_config["max_file_size"] / 1024 / 1024:.0f}MB'}), 413
        
        # Check if format is supported in this tier
        source_format = get_file_extension(file.filename).lower()
        if source_format not in tier_config['supported_formats'] or target_format not in tier_config['supported_formats']:
            return jsonify({'error': f'Format conversion not available in {tier} tier. Upgrade to Pro or Premium.'}), 403
        
        file_content = file.read()
        original_filename = secure_filename(file.filename)
        base_filename = original_filename.rsplit('.', 1)[0]
        
        logger.info(f"[{tier}] Converting {original_filename} from {source_format} to {target_format}")
        
        # Handle image conversions
        if source_format in ['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'] and target_format in ['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp']:
            output = FileConverter.image_convert(file_content, target_format)
            output_filename = f"{base_filename}.{target_format}"
            
            log_conversion(api_key, source_format, target_format, file_size)
            
            return send_file(
                output,
                mimetype=get_mimetype(target_format),
                as_attachment=True,
                download_name=output_filename
            )
        
        # Handle text-based conversions
        text_formats = ['txt', 'csv', 'json', 'xml', 'html']
        
        try:
            if source_format in text_formats:
                text_content = file_content.decode('utf-8')
            elif source_format == 'pdf':
                text_content = FileConverter.extract_text_from_pdf(file_content)
            elif source_format == 'docx':
                doc = Document(io.BytesIO(file_content))
                text_content = '\n'.join([p.text for p in doc.paragraphs])
            elif source_format == 'xlsx':
                df = pd.read_excel(io.BytesIO(file_content))
                text_content = df.to_csv(index=False)
            else:
                return jsonify({'error': f'Cannot read {source_format} files'}), 400
        except Exception as e:
            logger.error(f"Error reading file: {str(e)}")
            return jsonify({'error': f'Error reading file: {str(e)}'}), 400
        
        # Perform conversion
        converted_content = None
        output_filename = f"{base_filename}.{target_format}"
        
        try:
            if target_format == 'json':
                if source_format == 'csv':
                    converted_content = FileConverter.csv_to_json(text_content)
                elif source_format == 'xml':
                    converted_content = FileConverter.xml_to_json(text_content)
                else:
                    converted_content = FileConverter.text_to_json(text_content)
            
            elif target_format == 'csv':
                if source_format == 'json':
                    converted_content = FileConverter.json_to_csv(text_content)
                else:
                    converted_content = FileConverter.text_to_csv(text_content)
            
            elif target_format == 'xml':
                if source_format == 'csv':
                    converted_content = FileConverter.csv_to_xml(text_content)
                elif source_format == 'json':
                    converted_content = FileConverter.json_to_xml(text_content)
                else:
                    converted_content = FileConverter.text_to_xml(text_content)
            
            elif target_format == 'html':
                if source_format == 'csv':
                    converted_content = FileConverter.csv_to_html(text_content)
                elif source_format == 'json':
                    converted_content = FileConverter.json_to_html(text_content)
                else:
                    converted_content = FileConverter.text_to_html(text_content)
            
            elif target_format == 'docx':
                output = FileConverter.text_to_docx(text_content)
                log_conversion(api_key, source_format, target_format, file_size)
                return send_file(
                    output,
                    mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                    as_attachment=True,
                    download_name=output_filename
                )
            
            elif target_format == 'txt':
                converted_content = text_content
            
            else:
                return jsonify({'error': f'Conversion from {source_format} to {target_format} not supported'}), 400
        
        except json.JSONDecodeError as e:
            return jsonify({'error': f'Invalid JSON format: {str(e)}'}), 400
        except ET.ParseError as e:
            return jsonify({'error': f'Invalid XML format: {str(e)}'}), 400
        except Exception as e:
            logger.error(f"Conversion error: {str(e)}")
            return jsonify({'error': f'Conversion error: {str(e)}'}), 400
        
        # Return converted file
        if converted_content:
            log_conversion(api_key, source_format, target_format, file_size)
            output = io.BytesIO(converted_content.encode('utf-8'))
            return send_file(
                output,
                mimetype=get_mimetype(target_format),
                as_attachment=True,
                download_name=output_filename
            )
        
        return jsonify({'error': 'Conversion failed'}), 500
    
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'supported_formats': list(ALLOWED_EXTENSIONS)
    })

@app.route('/api/formats', methods=['GET'])
def get_formats():
    """Get supported file formats"""
    formats = {
        'image': ['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
        'document': ['pdf', 'docx', 'txt'],
        'data': ['json', 'csv', 'xlsx', 'xml', 'html']
    }
    return jsonify(formats)

@app.route('/api/tier/<api_key>', methods=['GET'])
def get_tier_info(api_key):
    """Get user tier information"""
    tier = get_user_tier(api_key)
    tier_config = TIERS[tier]
    daily_count = count_conversions_since(api_key, hours=24)
    hourly_count = count_conversions_since(api_key, hours=1)
    
    return jsonify({
        'tier': tier,
        'daily_conversions': {
            'used': daily_count,
            'limit': tier_config['conversions_per_day']
        },
        'hourly_conversions': {
            'used': hourly_count,
            'limit': tier_config['conversions_per_hour']
        },
        'max_file_size_mb': tier_config['max_file_size'] / 1024 / 1024
    })

def get_mimetype(format_str):
    """Get MIME type for file format"""
    mimetypes = {
        'json': 'application/json',
        'csv': 'text/csv',
        'xml': 'application/xml',
        'html': 'text/html',
        'txt': 'text/plain',
        'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'png': 'image/png',
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'gif': 'image/gif',
        'bmp': 'image/bmp',
        'webp': 'image/webp',
        'pdf': 'application/pdf'
    }
    return mimetypes.get(format_str.lower(), 'application/octet-stream')

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 50MB'}), 413

@app.errorhandler(429)
def ratelimit_handler(e):
    return jsonify({'error': str(e.description)}), 429

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Run with debug=False for production
    # Set debug=True only for development
    app.run(
        debug=False,
        host='0.0.0.0',
        port=5000,
        threaded=True
    )
