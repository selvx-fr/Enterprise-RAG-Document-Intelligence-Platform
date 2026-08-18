import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.ml.training.train_classifier import train_all_models
from app.db.database import init_db, SessionLocal
from app.db.repositories import ModelRepository

def main():
    print("==================================================")
    print("   Enterprise ML Model Training & Optimization   ")
    print("==================================================")
    
    init_db()
    db = SessionLocal()
    
    print("1. Loading dataset and training candidate classifiers (LR, RF, XGB, LGBM)...")
    results = train_all_models()
    
    print("\n2. Training Performance Summary:")
    print(f"   --> Selected Best Model: {results['best_model']} (F1: {results['best_f1']})")
    
    for m_name, data in results["models_evaluated"].items():
        metrics = data["metrics"]
        print(f"   [{m_name}] Accuracy: {metrics['accuracy']} | Precision: {metrics['precision']} | Recall: {metrics['recall']} | F1: {metrics['f1_score']} | Train Time: {data['training_time_sec']}s")
        
        # Save to database registry
        ModelRepository.register_model(
            db,
            model_name=m_name,
            model_type=m_name,
            metrics=metrics,
            training_time=data["training_time_sec"],
            inference_time=data["inference_time_ms"],
            artifact_path=results["artifact_path"],
            is_active=(m_name == results["best_model"])
        )

    db.close()
    print("\nModels successfully evaluated and registered in platform database.")

if __name__ == "__main__":
    main()
