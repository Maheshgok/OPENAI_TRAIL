# Cloud Run Async Invoice Processor
# This version integrates with your traditional system

import os
import json
import base64
import logging
import requests
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from google.cloud import storage, firestore
from openai import OpenAI
import uuid

app = Flask(__name__)
CORS(app)

# Initialize clients
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
storage_client = storage.Client()
firestore_client = firestore.Client()

# Configuration
bucket_name = os.getenv('GCS_BUCKET_NAME')
results_collection = os.getenv('FIRESTORE_COLLECTION', 'invoice_analysis_results')

@app.route('/process-invoice', methods=['POST'])
def process_invoice_async():
    """
    Async processing endpoint for traditional system integration
    Input: { "bucket_path": "invoices/uuid/image.jpg", "job_id": "uuid" }
    """
    try:
        data = request.get_json()
        bucket_path = data.get('bucket_path')
        job_id = data.get('job_id')
        
        if not bucket_path or not job_id:
            return jsonify({"error": "bucket_path and job_id required"}), 400
        
        # Update status to processing
        update_job_status(job_id, 'processing', 'Starting analysis...')
        
        # Download image from bucket
        blob = storage_client.bucket(bucket_name).blob(bucket_path)
        image_data = blob.download_as_bytes()
        
        # Update status
        update_job_status(job_id, 'processing', 'Sending to OpenAI...')
        
        # Process with OpenAI
        base64_image = base64.b64encode(image_data).decode('utf-8')
        openai_result = send_to_openai(base64_image)
        
        if openai_result["success"]:
            # Parse results and save to Firestore
            invoice_data = parse_invoice_response(openai_result["content"])
            
            result_doc = {
                "job_id": job_id,
                "status": "completed",
                "timestamp": datetime.utcnow(),
                "bucket_path": bucket_path,
                "invoice_data": invoice_data,
                "openai_response": openai_result,
                "message": "Analysis completed successfully"
            }
            
            # Save to Firestore
            firestore_client.collection(results_collection).document(job_id).set(result_doc)
            
            return jsonify({"success": True, "job_id": job_id, "status": "completed"})
        else:
            # Handle OpenAI failure
            update_job_status(job_id, 'failed', f'OpenAI error: {openai_result["error"]}')
            return jsonify({"success": False, "job_id": job_id, "error": openai_result["error"]}), 500
            
    except Exception as e:
        logging.error(f"Processing failed for job {job_id}: {str(e)}")
        if 'job_id' in locals():
            update_job_status(job_id, 'failed', f'Processing error: {str(e)}')
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/status/<job_id>', methods=['GET'])
def get_job_status(job_id):
    """Get job status from Firestore"""
    try:
        doc = firestore_client.collection(results_collection).document(job_id).get()
        if doc.exists:
            return jsonify(doc.to_dict())
        else:
            return jsonify({"error": "Job not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def update_job_status(job_id, status, message):
    """Update job status in Firestore"""
    try:
        doc_ref = firestore_client.collection(results_collection).document(job_id)
        doc_ref.set({
            "job_id": job_id,
            "status": status,
            "message": message,
            "updated_at": datetime.utcnow()
        }, merge=True)
    except Exception as e:
        logging.error(f"Failed to update status for {job_id}: {str(e)}")

def send_to_openai(base64_image):
    """Send image to OpenAI for analysis"""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": """You are an expert OCR and invoice parser for Indian businesses.

1. Extract all relevant invoice fields and return JSON only.
2. Structure the JSON as:
   - InvoiceDetails (number, date, buyer, seller, line items, totals, taxes)
   - SuggestedJournalEntries: array of double-entry transactions
     Each entry must include:
       {
         "DebitAccount": "",
         "CreditAccount": "",
         "Amount": 0.0,
         "Narration": ""
       }

3. Ensure journal entries follow Indian Accounting Standards (Ind AS) conventions.
4. Do not include explanations, only JSON."""
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=1000
        )
        
        return {
            "success": True,
            "content": response.choices[0].message.content,
            "model": response.model,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def parse_invoice_response(content):
    """Parse OpenAI response to extract invoice data"""
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"raw_content": content}

if __name__ == '__main__':
    port = int(os.getenv('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)