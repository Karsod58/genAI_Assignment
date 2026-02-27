import requests
import time
import json

# Upload and analyze the Tesla PDF
url = "http://localhost:8000/analyze"
files = {"file": open("data/TSLA-Q2-2025-Update.pdf", "rb")}
data = {"query": "What are the key financial highlights from this Tesla report?"}

print("Uploading Tesla Q2 2025 report...")
response = requests.post(url, files=files, data=data)
result = response.json()

print(f"\nResponse: {json.dumps(result, indent=2)}")

if "job_id" in result:
    job_id = result["job_id"]
    print(f"\nJob ID: {job_id}")
    print("Polling for results...")
    
    # Poll for results
    for i in range(60):  # Poll for up to 2 minutes
        time.sleep(2)
        status_response = requests.get(f"http://localhost:8000/result/{job_id}")
        status_data = status_response.json()
        
        print(f"\nStatus: {status_data['status']}")
        
        if status_data["status"] == "completed":
            print("\n" + "="*80)
            print("ANALYSIS RESULT:")
            print("="*80)
            print(status_data["analysis"])
            break
        elif status_data["status"] == "failed":
            print(f"\nError: {status_data.get('error', 'Unknown error')}")
            break
        elif status_data["status"] == "running":
            print("Analysis in progress...")
else:
    print("Failed to queue job")
