from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_pipeline():
    print("--- 1. Testing Health Check ---")
    res = client.get('/api/health')
    assert res.status_code == 200, f'Health check failed: {res.text}'
    print("Health check response:", res.json())

    print("\n--- 2. Testing Single Classification ---")
    res = client.post('/api/classify-single', json={
        'title': 'Artificial Intelligence: A Modern Approach',
        'author': 'Russell, Stuart and Norvig, Peter',
        'subjects': 'Artificial intelligence; Computer science',
        'summary': 'The leading textbook in Artificial Intelligence.'
    })
    assert res.status_code == 200, f'Single classify failed: {res.text}'
    data = res.json()
    print("Single classification result:", data['result']['ddc_code'], data['result']['call_number'])
    print("Generated MARC 082:", data['marc_sample']['tag_082'])
    print("Generated MARC 952:", data['marc_sample']['tag_952'])

    print("\n--- 3. Testing Batch Upload (sample_books.csv) ---")
    with open('test_data/sample_books.csv', 'rb') as f:
        upload_res = client.post('/api/upload', files={'file': ('sample_books.csv', f, 'text/csv')})
    assert upload_res.status_code == 200, f'Upload failed: {upload_res.text}'
    upload_data = upload_res.json()
    session_id = upload_data['session_id']
    print("Upload successful, session_id:", session_id, "records:", upload_data['total_records'])

    print("\n--- 4. Testing Batch Classification ---")
    batch_res = client.post('/api/batch-classify', json={
        'session_id': session_id,
        'provider': 'offline'
    })
    assert batch_res.status_code == 200, f'Batch classify failed: {batch_res.text}'
    batch_data = batch_res.json()
    print(f"Batch classified {batch_data['total_classified']} records successfully.")

    print("\n--- 5. Testing Export to Koha .MRC ---")
    export_res = client.get(f'/api/export/{session_id}/mrc')
    assert export_res.status_code == 200, f'Export failed: {export_res.text}'
    assert len(export_res.content) > 0, 'Exported content empty'
    print(f"Exported enriched .mrc file ({len(export_res.content)} bytes).")

    print("\n--- 6. Testing Export to Excel Audit Report ---")
    excel_res = client.get(f'/api/export/{session_id}/xlsx')
    assert excel_res.status_code == 200, f'Export failed: {excel_res.text}'
    assert len(excel_res.content) > 0, 'Exported excel empty'
    print(f"Exported audit excel file ({len(excel_res.content)} bytes).")

    print("\n=============================================")
    print("  ALL VERIFICATION TESTS PASSED SUCCESSFULLY! ")
    print("=============================================")

if __name__ == '__main__':
    test_pipeline()
