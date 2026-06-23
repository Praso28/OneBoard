import pandas as pd
from pymongo import MongoClient
import requests
import json

# Connect to MongoDB database
client = MongoClient('mongodb://localhost:27017/')
rag_db = client['RAG']
books_collection = rag_db['academic_books']

def ingest_metadata(source, source_type):
    if source_type == 'api':
        # Make API request and get metadata
        response = requests.get(f'https://{source}/metadata')
        data = json.loads(response.text)
    elif source_type == 'csv':
        # Load CSV file into pandas dataframe
        df = pd.read_csv(f'/{source}.csv')

    # Clean and transform metadata as needed
    cleaned_data = pd.json_normalize(data, record_path='authors')

    try:
        books_collection.insert_many(cleaned_data.to_dict(orient='records'))
        print('Metadata ingested successfully.')
    except Exception as e:
        print(f'Error ingesting metadata: {str(e)}')

# Example usage: ingest data from API
ingest_metadata('api_academic_books', 'api')
# Example usage: ingest data from CSV file
ingest_metadata('academic_books_data', 'csv')