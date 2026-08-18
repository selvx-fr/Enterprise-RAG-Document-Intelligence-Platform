import os
import csv
import json
from typing import List, Dict

CATEGORIES_DATA = {
    "HR": [
        "Employee Paid Time Off (PTO) and Vacation Guidelines: Full-time employees accrue 20 days of paid vacation per calendar year. Vacation requests exceeding 5 consecutive business days require supervisor approval at least two weeks in advance. Unused PTO up to 5 days can be rolled over to the subsequent fiscal year.",
        "Parental and Maternity Leave Policy: Eligible parents receive 16 weeks of 100% paid parental leave following the birth, adoption, or foster placement of a child. Health and retirement benefits remain fully active throughout the leave period.",
        "Health Benefits and Wellness Program: Comprehensive medical, dental, and vision insurance coverage begins on the first day of the month following employment. The company contributes 85% of monthly premiums for employees and 65% for dependents.",
        "Annual Performance Review and Promotion Matrix: Performance evaluations occur bi-annually in June and December. Ratings range from 1 (Needs Improvement) to 5 (Exceeds Expectations), determining merit increases and equity refresher grants.",
        "Employee Onboarding and Equipment Provisioning: New hires receive standard issue enterprise laptops, dual monitors, and a $500 home office ergonomics stipend within their first week.",
        "Workplace Conduct and Anti-Harassment Standards: Zero tolerance policy for discrimination or harassment based on race, gender, religion, or sexual orientation. Reports are investigated confidentially by Human Resources within 48 hours."
    ],
    "Finance": [
        "Q3 Fiscal Financial Performance and Earnings Report: Consolidated revenue reached $48.2 million, representing an 18.5% year-over-year increase. Operating margin improved to 24.3% driven by software subscription growth and operational efficiencies.",
        "Enterprise Capital Expenditure and Budget Allocation: Capital expenditure for Q4 is capped at $6.5 million, prioritizing data center upgrades, GPU compute cluster acquisitions, and cloud migration infrastructure.",
        "Travel and Corporate Expense Reimbursement Policy: Business travel expenses including economy airfare, hotel stays up to $250/night, and daily per-diem meal allowances of $75 must be submitted via Concur within 30 days.",
        "Annual External Audit and Sarbanes-Oxley Compliance: The independent audit concluded with an unqualified opinion, affirming that internal financial controls and balance sheets adhere strictly to GAAP standards.",
        "Accounts Payable and Invoice Payment Terms: Standard vendor payment terms are Net 45 days from receipt of a verified electronic invoice and matching purchase order.",
        "Quarterly Dividend and Stock Repurchase Program: The Board of Directors authorized a quarterly cash dividend of $0.35 per common share and a $50 million share repurchase program."
    ],
    "Legal": [
        "Mutual Non-Disclosure Agreement (NDA): Receiving Party agrees to hold all proprietary trade secrets, technical architecture, and customer lists in strict confidence for a period of 5 years from disclosure date.",
        "Master Services Agreement (MSA) - Limitation of Liability: Neither party shall be liable for indirect, incidental, consequential, or punitive damages. Total aggregate liability is capped at fees paid in the preceding 12 months.",
        "Intellectual Property Rights and Work Made for Hire: All inventions, software source code, patents, and designs developed by employees within the scope of employment belong solely and exclusively to the company.",
        "Enterprise SaaS Service Level Agreement (SLA): Provider guarantees 99.95% monthly uptime. If uptime drops below threshold, customer is entitled to a 10% service credit upon written notification.",
        "Dispute Resolution and Governing Jurisdiction: This agreement is governed by the laws of the State of Delaware. Any disputes shall be resolved through binding arbitration under AAA rules in Wilmington.",
        "Data Processing Addendum (DPA) and GDPR Standard Clauses: Vendor processes personal data solely on documented customer instructions and maintains technical measures preventing unauthorized disclosure."
    ],
    "Technical": [
        "Microservices Architecture and API Gateway Specifications: The system utilizes asynchronous event-driven FastAPI microservices behind Kong API Gateway with JWT rate-limiting set to 1000 requests per minute.",
        "Vector Database Cluster and Indexing Parameters: Qdrant vector database is configured with HNSW indexing (m=16, ef_construct=100) using Cosine distance for 384-dimensional dense sentence embeddings.",
        "Continuous Integration and Continuous Deployment (CI/CD) Pipeline: Automated GitLab CI pipelines execute unit tests, security vulnerability scans with Snyk, and build multi-arch Docker images deployed to Kubernetes.",
        "Database Sharding and High Availability Setup: PostgreSQL 16 master-replica configuration with automated failover managed by Patroni, supporting 10,000 queries per second with sub-5ms read latency.",
        "Transformer Model Fine-Tuning and Distillation Pipeline: DistilBERT document classification models are fine-tuned using Hugging Face Transformers with AdamW optimizer, learning rate 2e-5, and FP16 mixed precision.",
        "Hybrid Search Algorithm Fusion: Reciprocal rank fusion combined with weighted linear score normalization combines BM25 Okapi sparse indices with dense neural sentence representations."
    ],
    "Policy": [
        "Enterprise Information Security Policy (EISP): All endpoints must enforce full disk encryption (BitLocker/FileVault), multi-factor authentication (MFA), and automated screen lockout after 5 minutes of inactivity.",
        "Remote and Hybrid Work Policy: Employees are permitted to work remotely up to 3 days per week with manager consent, provided core business hours (10 AM to 4 PM local time) are observed.",
        "Password Complexity and Credential Rotation Guidelines: Passwords must contain a minimum of 14 characters, combining uppercase, lowercase, numbers, and special symbols, rotated every 90 days.",
        "Data Retention and Disposal Policy: Customer transaction records must be retained for 7 years per regulatory mandates, after which cryptographic erasure and secure physical disposal are enforced.",
        "Clean Desk and Physical Security Protocol: Whiteboards containing architectural designs must be erased after meetings, and confidential printed materials shredded before leaving premises.",
        "Acceptable Use of Artificial Intelligence and LLM Tools: Employees must not input proprietary customer data or source code into unapproved public generative AI tools without security review."
    ],
    "Research": [
        "Empirical Benchmark Study on Hybrid Retrieval in RAG Systems: Experimental analysis demonstrates that combining dense embeddings with BM25 yields an 18.4% improvement in MRR over pure dense retrieval on domain corpora.",
        "Comparative Analysis of Cross-Encoder Rerankers for Domain QA: Evaluating BGE-Reranker vs MiniLM Cross-Encoder shows a 12% boost in NDCG@5 with a modest 45ms latency overhead per 20 candidate passages.",
        "Quantization and Inference Optimization of LLMs on Edge Devices: 4-bit AWQ and GGUF quantization techniques reduce GPU VRAM footprint by 65% with less than 0.8% degradation in Perplexity.",
        "Hallucination Detection via Token Probability and Grounded Citation Graph: Novel method for detecting non-grounded claims in generative RAG answers using semantic entailment checking against cited source chunks.",
        "Sparse vs Dense Retrieval under Vocabulary Mismatch Scenarios: Deep study highlighting BM25 failure modes on synonym-rich queries and how hybrid fusion mitigates recall drops.",
        "Survey of Explainable AI Methods for Deep Transformer Classification: Investigating Integrated Gradients, SHAP, and LIME for interpreting feature attributions in BERT-based document sorting."
    ],
    "General": [
        "Annual Company All-Hands and Global Strategy Meeting: The CEO announced the 2026 strategic roadmap focusing on AI-driven enterprise automation, customer expansion, and international office launches.",
        "Q2 Employee Recognition and Innovation Awards: Congratulations to the Infrastructure Engineering team for achieving zero downtime during the major cloud data migration initiative.",
        "Corporate Social Responsibility and Sustainability Initiative: The organization commits to achieving carbon-neutral operations by 2030 through renewable energy contracts and zero-waste office initiatives.",
        "Office Relocation and Modern Facilities Announcement: The headquarters will move to the new Innovation Tower downtown, featuring collaborative spaces, private focus pods, and advanced laboratory equipment.",
        "Quarterly Hackathon and Innovation Challenge: Registration opens next Monday for the 48-hour hackathon with cash prizes and incubation funding for promising internal AI prototypes.",
        "Community Outreach and STEM Education Mentorship: Employees are granted 16 hours of paid volunteer time per year to mentor local high school students in computer science and mathematics."
    ]
}

QA_EVALUATION_DATASET = [
    {
        "question": "How many days of paid vacation do full-time employees accrue each year?",
        "ground_truth": "Full-time employees accrue 20 days of paid vacation per calendar year.",
        "category": "HR",
        "expected_keywords": ["20 days", "vacation", "accrue", "paid"]
    },
    {
        "question": "What is the paid parental leave duration for new parents?",
        "ground_truth": "Eligible parents receive 16 weeks of 100% paid parental leave following birth, adoption, or foster placement.",
        "category": "HR",
        "expected_keywords": ["16 weeks", "paid parental leave", "100%"]
    },
    {
        "question": "What was the consolidated revenue and operating margin in Q3?",
        "ground_truth": "Consolidated revenue reached $48.2 million (18.5% YoY increase) with an operating margin of 24.3%.",
        "category": "Finance",
        "expected_keywords": ["$48.2 million", "18.5%", "24.3%", "operating margin"]
    },
    {
        "question": "What is the cap on total aggregate liability under the Master Services Agreement?",
        "ground_truth": "Total aggregate liability is capped at the fees paid in the preceding 12 months.",
        "category": "Legal",
        "expected_keywords": ["preceding 12 months", "fees paid", "capped"]
    },
    {
        "question": "What distance metric and dimensionality are configured for the Qdrant vector database?",
        "ground_truth": "Qdrant vector database is configured with Cosine distance for 384-dimensional dense sentence embeddings.",
        "category": "Technical",
        "expected_keywords": ["Cosine distance", "384-dimensional", "dense sentence embeddings"]
    },
    {
        "question": "What are the password complexity requirements under the enterprise security policy?",
        "ground_truth": "Passwords must contain a minimum of 14 characters with uppercase, lowercase, numbers, and symbols, rotated every 90 days.",
        "category": "Policy",
        "expected_keywords": ["14 characters", "uppercase", "lowercase", "90 days"]
    },
    {
        "question": "What improvement in MRR was demonstrated by hybrid retrieval over pure dense retrieval?",
        "ground_truth": "Combining dense embeddings with BM25 yielded an 18.4% improvement in MRR over pure dense retrieval.",
        "category": "Research",
        "expected_keywords": ["18.4%", "MRR", "hybrid retrieval", "dense embeddings", "BM25"]
    },
    {
        "question": "By what year does the company commit to carbon-neutral operations?",
        "ground_truth": "The organization commits to achieving carbon-neutral operations by 2030.",
        "category": "General",
        "expected_keywords": ["2030", "carbon-neutral"]
    }
]

def generate_datasets():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    dataset_dir = os.path.join(base_dir, "ml", "datasets")
    eval_dir = os.path.join(base_dir, "data", "evaluation")
    raw_dir = os.path.join(base_dir, "data", "raw")
    
    os.makedirs(dataset_dir, exist_ok=True)
    os.makedirs(eval_dir, exist_ok=True)
    os.makedirs(raw_dir, exist_ok=True)

    # 1. Generate classification CSV
    csv_path = os.path.join(dataset_dir, "document_classification.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "category"])
        for cat, samples in CATEGORIES_DATA.items():
            for sample in samples:
                writer.writerow([sample, cat])
    print(f"Generated classification dataset with {sum(len(v) for v in CATEGORIES_DATA.values())} samples at {csv_path}")

    # 2. Generate QA Evaluation JSON
    qa_path = os.path.join(eval_dir, "enterprise_qa_benchmark.json")
    with open(qa_path, "w", encoding="utf-8") as f:
        json.dump(QA_EVALUATION_DATASET, f, indent=2)
    print(f"Generated QA evaluation benchmark dataset at {qa_path}")

    # 3. Generate sample raw documents for immediate platform ingestion
    for cat, samples in CATEGORIES_DATA.items():
        doc_filename = f"{cat}_Enterprise_Document_2026.txt"
        doc_path = os.path.join(raw_dir, doc_filename)
        with open(doc_path, "w", encoding="utf-8") as f:
            f.write(f"=== ENTERPRISE {cat.upper()} OFFICIAL DOCUMENTATION (2026) ===\n\n")
            for idx, s in enumerate(samples, start=1):
                f.write(f"Section {idx}. {s}\n\n")
    print(f"Generated sample raw text documents in {raw_dir}")

if __name__ == "__main__":
    generate_datasets()
