try:
    from datasets import Dataset
    print("from datasets import Dataset: SUCCESS")
    print(f"Dataset class: {Dataset}")
except ImportError as e:
    print(f"from datasets import Dataset: FAILED - {e}")
except Exception as e:
    print(f"An error occurred: {e}")
