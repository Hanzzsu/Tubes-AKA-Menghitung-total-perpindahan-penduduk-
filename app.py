"""Flask HTTP adapter. Algorithms, preprocessing and timers are unchanged."""
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory, send_file
from service import dataset_info, run
from utils.preprocessing import DATA

FRONTEND = Path(__file__).resolve().parent / 'frontend'
app = Flask(__name__, static_folder=str(FRONTEND), static_url_path='/assets')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024

@app.get('/')
def home():
    return send_from_directory(FRONTEND, 'index.html')

@app.get('/api/dataset')
def get_dataset():
    return jsonify(dataset_info())

@app.post('/api/benchmark')
def post_benchmark():
    try:
        return jsonify(run(request.get_json(silent=True)))
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except ArithmeticError as exc:
        return jsonify(error=str(exc)), 422

@app.get('/api/download-dataset')
def download_dataset():
    return send_file(DATA, as_attachment=True, download_name='migrasi_bps_2022.xlsx')

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
