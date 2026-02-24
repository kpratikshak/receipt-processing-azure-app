# receipt-processing-azure-app
# azure-resume-challenge

### Automated Receipt Processing System

This project outlines how to replicate the AWS-based Automated Receipt Processing System using Azure Functions 
and native Azure AI services. By moving to Azure, we leverage  OCR capabilities and serverless scaling.
 Processing Setup: Creating the Azure Function

The heart of the system is an Azure Function (Python or C#).

Logic Flow:

Trigger: The function is triggered by a new file in Blob Storage.

Analyze: The function sends the Blob URL to the Azure AI Document Intelligence (Form Recognizer) API using the pre-built receipt model.

Transform: The API returns structured JSON (Merchant Name, Total, Tax, Date).

Save: The Function writes this JSON directly to Cosmos DB.

3. Notification Setup: Azure Communication Services

Provision an Azure Communication Services resource.

Verify your domain or use a sender email address.

Add logic to the Azure Function to trigger an email once the Cosmos DB write is successful.
      
    
🗑️ Clean Up (Azure Cost Management)


Delete Resource Group: The most efficient way is to delete the entire Resource Group containing the storage, function, and database.

Purge AI Resources: If you used a "Commitment Tier" for Document Intelligence, ensure it is set back to "Pay-as-you-go" or deleted.

Storage Retention: Clear the Blob container before deletion to ensure metadata associated with blobs is also purged.
