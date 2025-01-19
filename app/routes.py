from flask import Blueprint, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/upload', methods=['POST'])
def upload_files():
    if 'files[]' not in request.files:
        return jsonify({'error': 'Inga filer valda'}), 400
    
    files = request.files.getlist('files[]')
    
    # TODO: Implementera filhantering i fas 2
    return jsonify({'message': 'Filer mottagna'}), 200

@main.route('/process', methods=['POST'])
def process_data():
    # TODO: Implementera databehandling i fas 3
    return jsonify({'message': 'Data processad'}), 200 