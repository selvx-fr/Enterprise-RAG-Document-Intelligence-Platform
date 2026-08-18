import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.db.database import init_db, SessionLocal
from app.db.repositories import EvaluationRepository
from app.evaluation.ragas_eval import ragas_evaluator
from app.evaluation.deepeval_eval import deepeval_evaluator

def main():
    print("==================================================")
    print("   Enterprise RAG Evaluation & Benchmarking Suite ")
    print("==================================================")

    init_db()
    db = SessionLocal()

    # 1. Run Ragas Evaluation
    print("\n1. Running Ragas Metric Benchmark (Context Precision, Recall, Faithfulness, Relevancy)...")
    ragas_results = ragas_evaluator.evaluate_benchmark(dataset_name="enterprise_qa_benchmark.json", sample_size=8)
    print(f"   --> Context Precision: {ragas_results['context_precision']}")
    print(f"   --> Context Recall:    {ragas_results['context_recall']}")
    print(f"   --> Faithfulness:      {ragas_results['faithfulness']}")
    print(f"   --> Answer Relevancy:  {ragas_results['answer_relevancy']}")
    print(f"   --> Ragas Overall:     {ragas_results['ragas_overall_score']}")

    rec_ragas = EvaluationRepository.save_evaluation(
        db,
        eval_type="RAGAS",
        dataset_name="enterprise_qa_benchmark.json",
        num_samples=ragas_results["num_evaluated_samples"],
        metrics=ragas_results,
        passed=True
    )

    # 2. Run DeepEval Evaluation
    print("\n2. Running DeepEval Metric Benchmark (G-Eval Faithfulness, Hallucination Rate)...")
    deepeval_results = deepeval_evaluator.run_deepeval_suite(dataset_name="enterprise_qa_benchmark.json")
    print(f"   --> G-Eval Faithfulness: {deepeval_results['g_eval_faithfulness']}")
    print(f"   --> Hallucination Rate:  {deepeval_results['hallucination_rate']}")
    print(f"   --> Status:              {deepeval_results['status']}")

    rec_deepeval = EvaluationRepository.save_evaluation(
        db,
        eval_type="DEEPEVAL",
        dataset_name="enterprise_qa_benchmark.json",
        num_samples=ragas_results["num_evaluated_samples"],
        metrics=deepeval_results,
        passed=deepeval_results["status"] == "PASSED"
    )

    db.close()
    print("\nEvaluation runs successfully stored in platform database.")

if __name__ == "__main__":
    main()
