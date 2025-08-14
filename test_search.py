import time
import requests
from opensearch_client import OpenSearchClient


def test_opensearch_connection():
    try:
        client = OpenSearchClient()
        info = client.client.info()
        print(f'OpenSearch connection successful')
        print(f'Version: {info['version']['number']}')
        print(f'Cluster: {info['cluster_name']}')
        return True
    except Exception as e:
        print(f'OpenSearch connection error: {e}')
        return False


def test_index_creation():
    print('\nTesting index creation...')
    
    try:
        client = OpenSearchClient()
        result = client.create_index()
        if result:
            print('Index created successfully')
        else:
            print('Index already exists')
        return True
    except Exception as e:
        print(f'Index creation error: {e}')
        return False


def test_document_loading():
    print('\nTesting document loading...')
    
    try:
        client = OpenSearchClient()
        client.load_sample_documents()
        print('Documents loaded successfully')
        return True
    except Exception as e:
        print(f'Document loading error: {e}')
        return False


def test_search_functionality():
    print('\nTesting search functionality...')
    
    client = OpenSearchClient()
    
    test_cases = [
        {
            'keyword': 'Python',
            'content_type': None,
            'description': 'Search "Python" across all types'
        },
        {
            'keyword': 'технологии',
            'content_type': 'technology',
            'description': 'Search "технологии" in technology type'
        },
        {
            'keyword': 'борщ',
            'content_type': 'cooking',
            'description': 'Search "борщ" in cooking type'
        },
        {
            'keyword': 'здоровье',
            'content_type': 'health',
            'description': 'Search "здоровье" in health type'
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f'\nTest {i}: {test_case['description']}')
        try:
            results = client.search_documents(
                test_case['keyword'], 
                test_case['content_type']
            )
            print(f'Found documents: {len(results)}')
            for j, result in enumerate(results[:2], 1):
                print(f'  {j}. {result['title']}')
        except Exception as e:
            print(f'Error: {e}')


def test_web_api():
    print('\nTesting web API...')
    
    base_url = 'http://localhost:8000'
    
    try:
        response = requests.get(f'{base_url}/health', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f'Web app status: {data['status']}')
        else:
            print(f'Web app unavailable: {response.status_code}')
            return False
    except requests.exceptions.RequestException as e:
        print(f'Web app unavailable: {e}')
        return False
    
    try:
        search_data = {
            'keyword': 'Python',
            'content_type': ''
        }
        response = requests.post(
            f'{base_url}/search',
            json=search_data,
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            print(f'API search working: found {data['total']} documents')
        else:
            print(f'API search error: {response.status_code}')
    except requests.exceptions.RequestException as e:
        print(f'API search error: {e}')


def main():
    print('Starting document search system tests')
    print('=' * 50)
    
    if not test_opensearch_connection():
        print('\nOpenSearch unavailable. Please ensure the service is running.')
        return
    
    if not test_index_creation():
        print('\nFailed to create index.')
        return
    
    if not test_document_loading():
        print('\nFailed to load documents.')
        return
    
    print('\nWaiting for documents to index...')
    time.sleep(3)
    
    test_search_functionality()
    
    test_web_api()
    
    print('\n' + '=' * 50)
    print('Testing completed')
    print('\nUsage instructions:')
    print('1. Open http://localhost:8000 in browser')
    print('2. Click "Initialize index"')
    print('3. Try searching by keywords')
    print('4. Use content type filters')


if __name__ == '__main__':
    main()