from flask import Blueprint, render_template, request, jsonify, current_app
import logging
from werkzeug.utils import secure_filename
import os
from .utils.file_handler import FileHandler
from .ai.service import AIService, AIExtractionError

# Konfigurera loggning
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

main = Blueprint('main', __name__)
file_handler = FileHandler()
ai_service = AIService()

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/upload', methods=['POST'])
def upload_files():
    """Hanterar filuppladdningar."""
    if 'files[]' not in request.files:
        return jsonify({'error': 'Inga filer valda'}), 400
    
    files = request.files.getlist('files[]')
    results = []
    
    for file in files:
        if file.filename == '':
            continue
            
        try:
            # Spara och processa filen
            file_path, file_type = file_handler.save_file(file)
            result = file_handler.process_file(file_path, file_type)
            
            results.append({
                'filename': file.filename,
                'text': result['text'],
                'metadata': result['metadata']
            })
            
        except ValueError as e:
            return jsonify({'error': str(e)}), 400
        except Exception as e:
            current_app.logger.error(f"Fel vid filuppladdning: {str(e)}")
            return jsonify({'error': 'Ett fel uppstod vid filhanteringen'}), 500
    
    return jsonify({
        'message': 'Filer mottagna och processade',
        'results': results
    }), 200

@main.route('/text', methods=['POST'])
def process_text():
    """Hanterar inklistrad text."""
    if not request.is_json:
        return jsonify({'error': 'Förfrågan måste vara JSON'}), 400
    
    data = request.get_json()
    if 'text' not in data or not data['text'].strip():
        return jsonify({'error': 'Ingen text tillhandahållen'}), 400
    
    # Spara texten som en temporär fil för konsistent hantering
    temp_file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], f"{secure_filename('text')}_{os.urandom(16).hex()}.txt")
    
    try:
        with open(temp_file_path, 'w', encoding='utf-8') as f:
            f.write(data['text'])
        
        result = file_handler.process_file(temp_file_path, 'text')
        
        return jsonify({
            'message': 'Text mottagen och processad',
            'text': result['text'],
            'metadata': result['metadata']
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Fel vid textbearbetning: {str(e)}")
        return jsonify({'error': 'Ett fel uppstod vid textbearbetningen'}), 500
    
    finally:
        # Rensa temporär fil
        try:
            os.remove(temp_file_path)
        except OSError:
            pass

@main.route('/process', methods=['POST'])
async def process_data():
    """Bearbetar den sammanställda texten med AI."""
    logger.info("Mottog /process-anrop")
    
    if not request.is_json:
        logger.error("Förfrågan saknar JSON")
        return jsonify({'error': 'Förfrågan måste vara JSON'}), 400
    
    data = request.get_json()
    if 'text' not in data or not data['text'].strip():
        logger.error("Ingen text att bearbeta")
        return jsonify({'error': 'Ingen text att bearbeta'}), 400
    
    try:
        logger.info("Påbörjar AI-extraktion")
        # Extrahera strukturerad data med AI
        extracted_data = await ai_service.extract_data(data['text'])
        logger.info("AI-extraktion klar")
        
        # Konvertera till dictionary för JSON-svar
        logger.info("Konverterar resultat till JSON")
        result = extracted_data.to_dict()
        logger.info("JSON-konvertering klar")
        
        return jsonify({
            'message': 'Data extraherad och validerad',
            'data': result
        }), 200
        
    except AIExtractionError as e:
        logger.error(f"AI-extraktionsfel: {str(e)}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Oväntat fel vid databearbetning: {str(e)}")
        return jsonify({'error': 'Ett oväntat fel uppstod vid databearbetningen'}), 500

@main.before_request
def cleanup_old_files():
    """Rensar gamla uppladdade filer före varje förfrågan."""
    file_handler.cleanup_old_files() 