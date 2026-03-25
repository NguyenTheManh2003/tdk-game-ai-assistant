from app.ingest.embedding_pipeline import run_embedding_pipeline

INPUT_FILE = "data/processed/chunked_documents.json"
OUTPUT_FILE = "data/processed/embeddings.jsonl"
BATCH_SIZE = 50


def main():
    run_embedding_pipeline(
        input_file=INPUT_FILE,
        output_file=OUTPUT_FILE,
        batch_size=BATCH_SIZE,
    )


if __name__ == "__main__":
    main()