#!/usr/bin/env python
"""Test script to verify full PDF generation workflow"""

import requests
import json
import time
import os

BASE_URL = 'http://localhost:5000'

def test_complete_workflow():
    """Test the complete workflow: login -> predict -> generate report"""
    
    print("=" * 60)
    print("TESTING COMPLETE PDF GENERATION WORKFLOW")
    print("=" * 60)
    
    session = requests.Session()
    
    # Step 1: Login
    print("\n1. Logging in...")
    login_response = session.post(
        f'{BASE_URL}/login',
        data={'username': 'admin', 'password': 'admin123'}
    )
    print(f"   Login Status: {login_response.status_code}")
    if login_response.status_code != 200:
        print(f"   ERROR: Login failed!")
        return False
    
    print("   ✓ Login successful")
    
    # Step 2: Make prediction
    print("\n2. Making prediction on test image...")
    test_image_path = 'data/processed/images/test/dental_desease_12800814-Behjoe_Mohammad_amin_12yo_02062021_102850_jpg.rf.8560b8e379201b1bbd3eec9eecd0df82.jpg'
    
    if not os.path.exists(test_image_path):
        print(f"   ERROR: Test image not found at {test_image_path}")
        return False
    
    with open(test_image_path, 'rb') as f:
        files = {'file': f}
        predict_response = session.post(
            f'{BASE_URL}/api/predict',
            files=files
        )
    
    print(f"   Predict Status: {predict_response.status_code}")
    if predict_response.status_code != 200:
        print(f"   ERROR: Prediction failed! Response text: {predict_response.text[:200]}")
        return False
    
    predict_data = predict_response.json()
    print(f"   ✓ Prediction successful")
    print(f"   - Cavities detected: {predict_data.get('num_cavities', 0)}")
    print(f"   - Original image path: {predict_data.get('original_image_path', 'N/A')}")
    print(f"   - Result image path: {predict_data.get('result_image_path', 'N/A')}")
    
    # Check if image paths exist
    original_path = predict_data.get('original_image_path', '')
    result_path = predict_data.get('result_image_path', '')
    
    if original_path and os.path.exists(original_path):
        print(f"   ✓ Original image file exists: {original_path}")
    else:
        print(f"   ✗ Original image file NOT found: {original_path}")
    
    if result_path and os.path.exists(result_path):
        print(f"   ✓ Result image file exists: {result_path}")
    else:
        print(f"   ✗ Result image file NOT found: {result_path}")
    
    # Step 3: Generate PDF report
    print("\n3. Generating PDF report...")
    
    report_data = {
        'name': 'Nguyễn Văn Test Report',
        'birth_date': '1990-06-15',
        'gender': 'Male',
        'phone': '0987654321',
        'address': 'Test Address',
        'exam_date': '2024-01-15',
        'original_image_path': original_path,
        'result_image_path': result_path,
        'cavities': predict_data.get('num_cavities', 0),
        'confidence_avg': 85.5,
        'processing_time': '250ms',
        'detections': predict_data.get('detections', [])
    }
    
    print(f"   Report data: {json.dumps(report_data, indent=2)[:300]}...")
    
    report_response = session.post(
        f'{BASE_URL}/api/generate_report',
        json=report_data
    )
    
    print(f"   Report Status: {report_response.status_code}")
    if report_response.status_code != 200:
        print(f"   ERROR: Report generation failed!")
        try:
            error_data = report_response.json()
            print(f"   Error details: {error_data}")
        except:
            print(f"   Response text: {report_response.text[:500]}")
        return False
    
    # Save the PDF
    pdf_filename = f'final_report_{int(time.time())}.pdf'
    with open(pdf_filename, 'wb') as f:
        f.write(report_response.content)
    
    file_size = len(report_response.content)
    print(f"   ✓ Report generated successfully")
    print(f"   - PDF file: {pdf_filename}")
    print(f"   - PDF size: {file_size} bytes")
    
    if file_size < 5000:
        print(f"   WARNING: PDF file is very small ({file_size} bytes) - images may not be included!")
    elif file_size > 50000:
        print(f"   SUCCESS: PDF file is large ({file_size} bytes) - images are likely included!")
    
    print("\n" + "=" * 60)
    print("WORKFLOW COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    
    return True

if __name__ == '__main__':
    try:
        test_complete_workflow()
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
