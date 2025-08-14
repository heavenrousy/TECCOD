import os
import time
from flask import Flask, render_template, request, jsonify
from opensearch_client import OpenSearchClient


app = Flask(__name__)

opensearch_host = os.getenv('OPENSEARCH_HOST', 'localhost').replace('http://', '').replace('https://', '')
opensearch_client = OpenSearchClient(host=opensearch_host)


@app.route('/')
def index():
    try:
        content_types = opensearch_client.get_available_content_types()
    except Exception:
        content_types = ['technology', 'cooking', 'education', 'travel', 'health']
    
    return render_template('index.html', content_types=content_types)


@app.route('/search', methods=['POST'])
def search():
    try:
        data = request.get_json()
        keyword = data.get('keyword', '').strip()
        content_type = data.get('content_type', '').strip()
        
        if not keyword:
            return jsonify({'error': 'Keyword is required'}), 400
        
        if not content_type:
            content_type = None
        
        results = opensearch_client.search_documents(keyword, content_type)
        
        return jsonify({
            'results': results,
            'total': len(results),
            'keyword': keyword,
            'content_type': content_type
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/init', methods=['POST'])
def initialize_index():
    try:
        opensearch_client.create_index()
        time.sleep(2)
        opensearch_client.load_sample_documents()
        return jsonify({'message': 'Index initialized successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/health')
def health():
    try:
        opensearch_client.client.info()
        return jsonify({'status': 'healthy', 'opensearch': 'connected'})
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)