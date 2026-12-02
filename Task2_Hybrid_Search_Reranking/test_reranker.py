
from sentence_transformers import CrossEncoder

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

print("TESTING LOCAL CROSS-ENCODER MODEL")
print("=" * 50)

try:
    model = CrossEncoder(
        MODEL_NAME,
        local_files_only=True
    )

    pairs = [
        (
            "What is the annual leave entitlement?",
            "HR-204: Employees receive 18 annual leave days."
        ),
        (
            "What is the annual leave entitlement?",
            "Employees must keep emergency exits clear."
        )
    ]

    scores = model.predict(pairs)

    for pair, score in zip(pairs, scores):
        print("\nQuestion:", pair[0])
        print("Document:", pair[1])
        print("Score:", float(score))

    print("\nSUCCESS: Cross-encoder loaded and predicted offline.")

except Exception as error:
    print("\nMODEL TEST FAILED")
    print(type(error).__name__, ":", error)
    print("\nWe will use a fallback if the local model cannot load.")

