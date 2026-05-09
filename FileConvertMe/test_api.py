import requests
import json

# Test API endpoints
print("=" * 60)
print("Testing ConvertSafe API")
print("=" * 60)

# Test 1: Health check
print("\n1. Testing /api/health endpoint:")
response = requests.get('http://localhost:5000/api/health')
print(f"Status: {response.status_code}")
print(json.dumps(response.json(), indent=2))

# Test 2: Get formats
print("\n2. Testing /api/formats endpoint:")
response = requests.get('http://localhost:5000/api/formats')
print(f"Status: {response.status_code}")
print(json.dumps(response.json(), indent=2))

# Test 3: Convert text to JSON
print("\n3. Testing file conversion (TXT to JSON):")
with open('test_file.txt', 'rb') as f:
    files = {'file': f}
    data = {'format': 'json'}
    response = requests.post('http://localhost:5000/api/convert', 
                             files=files, data=data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("✓ Conversion successful!")
        print("Converted JSON content:")
        # The response is the converted file, so print it
        print(response.text[:200] + "..." if len(response.text) > 200 else response.text)
        
        # Save the result
        with open('test_output.json', 'wb') as out:
            out.write(response.content)
        print("\n✓ Output saved to test_output.json")
    else:
        print(f"✗ Conversion failed: {response.text}")

# Test 4: Convert text to CSV
print("\n4. Testing file conversion (TXT to CSV):")
with open('test_file.txt', 'rb') as f:
    files = {'file': f}
    data = {'format': 'csv'}
    response = requests.post('http://localhost:5000/api/convert', 
                             files=files, data=data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("✓ Conversion successful!")
        print("Converted CSV content:")
        print(response.text[:200] + "..." if len(response.text) > 200 else response.text)
        
        # Save the result
        with open('test_output.csv', 'wb') as out:
            out.write(response.content)
        print("\n✓ Output saved to test_output.csv")
    else:
        print(f"✗ Conversion failed: {response.text}")

# Test 5: Convert text to XML
print("\n5. Testing file conversion (TXT to XML):")
with open('test_file.txt', 'rb') as f:
    files = {'file': f}
    data = {'format': 'xml'}
    response = requests.post('http://localhost:5000/api/convert', 
                             files=files, data=data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("✓ Conversion successful!")
        print("Converted XML content (first 300 chars):")
        print(response.text[:300])
        
        # Save the result
        with open('test_output.xml', 'wb') as out:
            out.write(response.content)
        print("\n✓ Output saved to test_output.xml")
    else:
        print(f"✗ Conversion failed: {response.text}")

print("\n" + "=" * 60)
print("All tests completed! ✓")
print("=" * 60)
