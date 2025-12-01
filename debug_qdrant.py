import os
from tools.qdrant_tool import QdrantTool

# Manually load .env
try:
    with open(".env", "r") as f:
        for line in f:
            if line.strip() and not line.startswith("#"):
                key, value = line.strip().split("=", 1)
                os.environ[key] = value
except Exception as e:
    print(f"Failed to load .env: {e}")

def check_qdrant():
    print("Connecting to Qdrant...")
    qdrant = QdrantTool()
    if not qdrant.client:
        print("Failed to connect to Qdrant.")
        return

    print("\n--- Collections ---")
    try:
        collections = qdrant.client.get_collections()
        for c in collections.collections:
            print(f"- {c.name}")
    except Exception as e:
        print(f"Error listing collections: {e}")

    print("\n--- Sample Data (code_chunks) ---")
    try:
        # Fetch 5 points with payload
        res = qdrant.client.scroll(
            collection_name="code_chunks",
            limit=5,
            with_payload=True,
            with_vectors=False
        )
        points, _ = res
        if not points:
            print("No data found in 'code_chunks'.")
        else:
            for p in points:
                print(f"ID: {p.id}")
                print(f"Payload: {p.payload}")
                print("-" * 20)
    except Exception as e:
        print(f"Error fetching data: {e}")

if __name__ == "__main__":
    check_qdrant()
