import os
import uuid
import logging
import datetime
import azure.functions as func
from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.identity import DefaultAzureCredential
from azure.cosmos import CosmosClient

# --- Global Initialization
# These are initialized once when the worker starts, not every time the function runs.
ENDPOINT = os.environ["AZURE_FORM_RECOGNIZER_ENDPOINT"]
COSMOS_DB_URL = os.environ["COSMOS_DB_URL"]
COSMOS_DB_DATABASE = "ReceiptsData"
COSMOS_DB_CONTAINER = "ProcessedReceipts"

credential = DefaultAzureCredential()
doc_client = DocumentAnalysisClient(endpoint=ENDPOINT, credential=credential)
cosmos_client = CosmosClient(COSMOS_DB_URL, credential=credential)
database = cosmos_client.get_database_client(COSMOS_DB_DATABASE)
container = database.get_container_client(COSMOS_DB_CONTAINER)

def main(myblob: func.InputStream):
    logging.info(f"Processing blob: {myblob.name} ({myblob.length} bytes)")

    try:
        # 1. Start Extraction - Streaming the blob directly instead of .read()
        poller = doc_client.begin_analyze_document("prebuilt-receipt", myblob)
        result = poller.result()

        # 2. Process and Save
        for receipt in result.documents:
            # Helper to extract values safely
            get_field = lambda f: receipt.fields.get(f).value if receipt.fields.get(f) else None
            
            merchant = get_field("MerchantName") or "Unknown"
            total = get_field("Total") or 0.0
            transaction_date = get_field("TransactionDate")

            # 3. Prepare Cosmos DB Item
            receipt_item = {
                "id": str(uuid.uuid4()),
                "partitionKey": merchant, 
                "merchantName": merchant,
                "totalAmount": total,
                "transactionDate": str(transaction_date) if transaction_date else None,
                "blobSource": myblob.name,
                "processedTimestamp": datetime.datetime.utcnow().isoformat()
            }

            # 4. Upsert to Cosmos DB
            container.upsert_item(receipt_item)
            logging.info(f"Successfully processed receipt from {merchant}")

    except Exception as e:
        logging.error(f"Error processing {myblob.name}: {str(e)}")
        # In a production environment, consider moving failed blobs to a 'poison' container
        raise e
