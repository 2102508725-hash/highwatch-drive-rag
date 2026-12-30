
from app.connectors.drive import sync_google_drive

def main():
    print("\nConnecting to Google Drive...")

    try:
        documents = sync_google_drive()

        print("\n========== SYNC RESULTS ==========")

        for doc in documents:
            print("File:", doc["file_name"])
            print("ID:", doc["doc_id"])
            print("Location:", doc["local_path"])
            print("---------------------------------")

        print("Total documents downloaded:", len(documents))

    except Exception as error:
        print("\nERROR:", error)

if __name__ == "__main__":
    main()

