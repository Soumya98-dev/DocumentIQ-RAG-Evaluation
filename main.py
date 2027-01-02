from app.ingestion import read_knowledge_base


def main():
    knowledge_base = read_knowledge_base()

    print(f"Total characters in knowledge base: " f"{len(knowledge_base):,}")


if __name__ == "__main__":
    main()
