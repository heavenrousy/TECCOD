import json
from typing import List, Dict, Optional
from opensearchpy import OpenSearch


class OpenSearchClient:
    def __init__(self, host: str = 'localhost', port: int = 9200):
        self.client = OpenSearch(
            hosts=[{'host': host, 'port': port}],
            http_compress=True,
            use_ssl=False,
            verify_certs=False,
            ssl_show_warn=False
        )
        self.index_name = 'documents'

    def create_index(self):
        index_body = {
            'settings': {
                'index': {
                    'number_of_shards': 1,
                    'number_of_replicas': 0
                }
            },
            'mappings': {
                'properties': {
                    'title': {'type': 'text', 'analyzer': 'standard'},
                    'content': {'type': 'text', 'analyzer': 'standard'},
                    'content_type': {'type': 'keyword'}
                }
            }
        }

        try:
            if not self.client.indices.exists(index=self.index_name):
                response = self.client.indices.create(
                    index=self.index_name,
                    body=index_body
                )
                print(f'Index {self.index_name} created successfully')
                return response
            print(f'Index {self.index_name} already exists')
            return None
        except Exception as e:
            print(f'Index creation error: {e}')
            return None

    def load_sample_documents(self):
        sample_documents = [
            {
                'title': 'Artificial Intelligence in modern world',
                'content': 'AI is becoming increasingly important in daily life. From virtual assistants to self-driving systems, AI transforms various industries.',
                'content_type': 'technology'
            },
            {
                'title': 'Classic borscht recipe',
                'content': 'Borscht is a traditional Ukrainian dish made from beets, cabbage, potatoes and meat. Preparation takes about 2-3 hours with fresh ingredients.',
                'content_type': 'cooking'
            },
            {
                'title': 'Python programming basics',
                'content': 'Python is a high-level programming language known for its simplicity and readability. Widely used in web development, data analysis and machine learning.',
                'content_type': 'education'
            },
            {
                'title': 'Europe travel: best cities',
                'content': 'Europe offers many amazing cities for travel. Paris, Rome, Barcelona, Prague - each has unique atmosphere and rich history.',
                'content_type': 'travel'
            },
            {
                'title': 'Healthy lifestyle: expert tips',
                'content': 'Maintaining healthy lifestyle includes proper nutrition, regular exercise, sufficient sleep and stress management. These factors help preserve health for years.',
                'content_type': 'health'
            }
        ]

        try:
            for i, doc in enumerate(sample_documents):
                response = self.client.index(
                    index=self.index_name,
                    body=doc,
                    id=i + 1
                )
                print(f'Document {i + 1} loaded: {response["result"]}')

            self.client.indices.refresh(index=self.index_name)
            print('All documents loaded successfully')

        except Exception as e:
            print(f'Document loading error: {e}')

    def search_documents(self, keyword: str, content_type: Optional[str] = None) -> List[Dict]:
        search_body = {
            'query': {
                'bool': {
                    'must': [{
                        'multi_match': {
                            'query': keyword,
                            'fields': ['title^2', 'content'],
                            'type': 'best_fields'
                        }
                    }]
                }
            },
            '_source': ['title', 'content'],
            'highlight': {
                'fields': {
                    'content': {
                        'fragment_size': 50,
                        'number_of_fragments': 1
                    }
                }
            }
        }

        if content_type:
            search_body['query']['bool']['filter'] = [
                {'term': {'content_type': content_type}}
            ]

        try:
            response = self.client.search(
                index=self.index_name,
                body=search_body,
                size=10
            )

            results = []
            for hit in response['hits']['hits']:
                source = hit['_source']
                snippet = source['content'][:50]
                if len(source['content']) > 50:
                    snippet += '...'
                if 'highlight' in hit and 'content' in hit['highlight']:
                    snippet = hit['highlight']['content'][0]

                results.append({
                    'title': source['title'],
                    'snippet': snippet
                })

            return results

        except Exception as e:
            print(f'Search error: {e}')
            return []

    def get_available_content_types(self) -> List[str]:
        try:
            response = self.client.search(
                index=self.index_name,
                body={
                    'size': 0,
                    'aggs': {
                        'content_types': {
                            'terms': {
                                'field': 'content_type',
                                'size': 10
                            }
                        }
                    }
                }
            )

            buckets = response['aggregations']['content_types']['buckets']
            return [bucket['key'] for bucket in buckets]

        except Exception as e:
            print(f'Content types retrieval error: {e}')
            return []