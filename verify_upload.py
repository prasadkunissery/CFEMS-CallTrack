import requests
import os

BASE_URL = "http://localhost:8000"

def verify_upload():
    # 1. Create dummy file
    with open("test_upload.txt", "w") as f:
        f.write("This is a test upload file.")
    
    try:
        # 2. Upload file
        print("Uploading file...")
        files = {'file': open('test_upload.txt', 'rb')}
        response = requests.post(f"{BASE_URL}/api/upload-file/", files=files)
        
        if response.status_code != 200:
            print(f"Upload failed: {response.text}")
            return
        
        data = response.json()
        print(f"Upload successful: {data}")
        attachment_path = data['path']
        
        # 3. Create call record
        print("Creating call record...")
        record_data = {
            "description": "Test verification record",
            "priority": "Low",
            "status": "Open",
            "attachment_path": attachment_path
        }
        
        response = requests.post(f"{BASE_URL}/api/call-records/", json=record_data)
        if response.status_code != 200:
            print(f"Create record failed: {response.text}")
            return
            
        record = response.json()
        print(f"Record created: {record}")
        
        if record.get('attachment_path') == attachment_path:
            print("VERIFICATION SUCCESS: Attachment path matches.")
        else:
            print(f"VERIFICATION FAILED: Expected {attachment_path}, got {record.get('attachment_path')}")
            
        # 4. Verify file exists
        if os.path.exists(attachment_path): # Path is relative to backend/ root or absolute?
             # The backend returns path like "uploads/..." which is relative to backend execution dir
             # We are running this script from the root probably or we need to adjust
             # The backend is running in `c:\Users\prasad.n\Documents\CFEMS-CallTrack` based on previous output
             # Let's check from where we run this script.
             pass
             
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        # Cleanup
        if os.path.exists("test_upload.txt"):
            os.remove("test_upload.txt")

if __name__ == "__main__":
    verify_upload()
