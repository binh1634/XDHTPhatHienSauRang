import requests

# First, save a patient
save_url = 'http://localhost:5000/api/save_patient'
patient_data = {
    'name': 'Test Patient',
    'age': 30,
    'gender': 'Male',
    'phone': '0123456789',
    'address': '123 Test Street'
}

save_response = requests.post(save_url, json=patient_data)
print(f"Save Patient Status: {save_response.status_code}")
if save_response.status_code == 201:
    patient_id = save_response.json()['patient_id']
    print(f"Patient ID: {patient_id}")
    
    # Now predict with patient_id
    url = 'http://localhost:5000/api/predict'
    files = {'file': open('data/processed/images/test/dental_desease_12800814-Behjoe_Mohammad_amin_12yo_02062021_102850_jpg.rf.8560b8e379201b1bbd3eec9eecd0df82.jpg', 'rb')}
    data = {
        'patient_id': patient_id,
        'mode': 'yolo'
    }
    
    response = requests.post(url, files=files, data=data)
    print(f"Predict Status Code: {response.status_code}")
    if response.status_code == 200:
        resp = response.json()
        print(f"Success: {resp['success']}")
        print(f"Num cavities: {resp['num_cavities']}")
        print(f"Patient Name: {resp['patient_data']['name']}")
        print(f"Patient Age: {resp['patient_data']['age']}")
        print(f"Detections: {len(resp['detections'])}")
    else:
        print(f"Error: {response.text}")
else:
    print(f"Save Error: {save_response.text}")