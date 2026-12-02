from pathlib import Path
import importlib.util

print("TASK 2 MODEL AVAILABILITY CHECK")
print("=" * 50)

packages = {
    "sentence_transformers": "Sentence Transformers",
    "sklearn": "Scikit-learn",
    "torch": "PyTorch",
    "numpy": "NumPy"
}

for package, description in packages.items():
    available = importlib.util.find_spec(package) is not None
    print(f"{description}: {'AVAILABLE' if available else 'NOT AVAILABLE'}")

print("\nLOCAL MODEL CACHE CHECK")
print("=" * 50)

cache_locations = [
    Path.home() / ".cache" / "huggingface" / "hub",
    Path.home() / ".cache" / "torch" / "sentence_transformers"
]

found = False

for location in cache_locations:
    if location.exists():
        models = list(location.iterdir())
        if models:
            found = True
            print(f"\nCache: {location}")
            for model in models[:10]:
                print("-", model.name)

if not found:
    print("No cached models found in the checked locations.")

print("\nCHECK COMPLETED")

