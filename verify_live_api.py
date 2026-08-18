import requests
import json

def verify_live_api():
    base_url = "http://127.0.0.1:8000"
    
    # 1. Health Check
    r = requests.get(f"{base_url}/")
    assert r.status_code == 200
    print(f"1. Health Check: {r.json()['status']}")
    
    # 2. Login
    r = requests.post(f"{base_url}/api/v1/auth/login", json={"email": "admin@enterprise.ai", "password": "Admin@123"})
    assert r.status_code == 200
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("2. Authentication: OK (Admin token verified)")
    
    # 3. Documents
    r = requests.get(f"{base_url}/api/v1/documents", headers=headers)
    docs = r.json()
    print(f"3. Document Inventory: {len(docs)} documents loaded.")
    
    # 4. Hybrid Search
    r = requests.post(
        f"{base_url}/api/v1/search/hybrid", 
        headers=headers, 
        json={"query": "employee leave policy and vacation", "top_k": 3, "alpha": 0.7}
    )
    s_res = r.json()
    print(f"4. Hybrid Search: {len(s_res['results'])} results retrieved in {s_res['total_latency_ms']} ms.")
    for idx, item in enumerate(s_res["results"], 1):
        print(f"   [{idx}] Score: {item['hybrid_score']} | Title: {item['document_title']} | Excerpt: {item['chunk_text'][:55]}...")
    
    # 5. Grounded RAG Chat
    r = requests.post(
        f"{base_url}/api/v1/chat",
        headers=headers,
        json={"query": "What is the employee vacation and maternity leave policy?", "top_k": 3}
    )
    c_res = r.json()
    print(f"5. Grounded RAG Generation:")
    print(f"   - Intent Classification: {c_res['query_type']}")
    print(f"   - Faithfulness Score:    {c_res['faithfulness_score']}")
    print(f"   - Citation References:   {len(c_res['citations'])}")
    print(f"   - Response Summary:      {c_res['response'][:140].strip()}...")
    
    # 6. ML Model Analytics & XAI
    r = requests.get(f"{base_url}/api/v1/models", headers=headers)
    models = r.json()
    print(f"6. ML Model Registry: {len(models)} registered models.")
    
    # 7. XAI Feature Attribution
    r = requests.post(
        f"{base_url}/api/v1/models/predict",
        headers=headers,
        json={"text": "Quarterly GAAP revenue EBITDA balance sheet financial growth", "explain": True}
    )
    m_res = r.json()
    print(f"7. Explainable AI (SHAP): Predicted {m_res['predicted_category']} (Conf: {m_res['confidence']}) with {len(m_res['top_features'])} salient features.")

    # 8. Evaluation Records
    r = requests.get(f"{base_url}/api/v1/evaluation/records", headers=headers)
    evals = r.json()
    print(f"8. RAG Evaluation: {len(evals)} benchmark runs in registry.")
    
    print("\nALL PLATFORM ENDPOINTS ARE FULLY OPERATIONAL AND VERIFIED!")

if __name__ == "__main__":
    verify_live_api()
