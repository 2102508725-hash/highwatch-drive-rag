import io
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload


BASE_DIR = Path(__file__).resolve().parents[2]

CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"
DOCUMENTS_DIR = BASE_DIR / "data" / "documents"

# Only this Google Drive folder will be scanned.
ROOT_FOLDER_ID = "1VFofaCWJT4F-QjmzftVxP70vUX2RdsGc"

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]

DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)

SUPPORTED_TYPES = {
    "application/pdf",
    "application/vnd.google-apps.document",
    "text/plain",
}

FOLDER_MIME_TYPE = "application/vnd.google-apps.folder"


def authenticate_google_drive():
    """Authenticate with Google Drive using OAuth."""
    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())

    if not creds or not creds.valid:
        if not CREDENTIALS_FILE.exists():
            raise FileNotFoundError(
                "credentials.json not found in project root"
            )

        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE), SCOPES
        )

        creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json())

    return build("drive", "v3", credentials=creds)


def list_folder_contents(service, folder_id):
    """List direct children of one Drive folder."""
    files = []
    page_token = None

    while True:
        response = service.files().list(
            q=f"'{folder_id}' in parents and trashed = false",
            pageSize=100,
            pageToken=page_token,
            fields="nextPageToken, files(id,name,mimeType,modifiedTime)",
            supportsAllDrives=True,
            includeItemsFromAllDrives=True,
        ).execute()

        files.extend(response.get("files", []))

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return files


def fetch_drive_documents():
    """Fetch supported documents only inside Nimbus_RAG_Test."""
    service = authenticate_google_drive()

    documents = []
    folders_to_visit = [ROOT_FOLDER_ID]
    visited_folders = set()

    while folders_to_visit:
        folder_id = folders_to_visit.pop()

        if folder_id in visited_folders:
            continue

        visited_folders.add(folder_id)

        items = list_folder_contents(service, folder_id)

        for file in items:
            mime_type = file.get("mimeType")

            if mime_type == FOLDER_MIME_TYPE:
                folders_to_visit.append(file["id"])

            elif mime_type in SUPPORTED_TYPES:
                documents.append(file)

    print(f"Found {len(documents)} supported documents in Nimbus_RAG_Test")

    return service, documents


def download_drive_document(service, file):
    """Download PDF/TXT or export Google Docs."""
    file_id = file["id"]
    file_name = file["name"]
    mime_type = file["mimeType"]

    if mime_type == "application/vnd.google-apps.document":
        content = service.files().export(
            fileId=file_id,
            mimeType="text/plain"
        ).execute()
        extension = ".txt"

    else:
        request = service.files().get_media(fileId=file_id)
        buffer = io.BytesIO()
        downloader = MediaIoBaseDownload(buffer, request)

        done = False
        while not done:
            _, done = downloader.next_chunk()

        content = buffer.getvalue()
        extension = ".pdf" if mime_type == "application/pdf" else ".txt"

    safe_name = "".join(
        c if c.isalnum() or c in "._- " else "_"
        for c in file_name
    )

    if not safe_name.lower().endswith(extension):
        safe_name += extension

    output_path = DOCUMENTS_DIR / f"{file_id}_{safe_name}"
    output_path.write_bytes(content)

    return str(output_path)


def sync_google_drive():
    """Synchronize supported documents from Nimbus_RAG_Test only."""
    service, files = fetch_drive_documents()

    downloaded = []

    for file in files:
        try:
            path = download_drive_document(service, file)

            downloaded.append({
                "doc_id": file["id"],
                "file_name": file["name"],
                "mime_type": file["mimeType"],
                "source": "gdrive",
                "local_path": path
            })

            print(f"Downloaded: {file['name']}")

        except Exception as error:
            print(f"Failed: {file['name']} - {error}")

    return downloaded
