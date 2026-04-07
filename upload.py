import os
import shutil
import uuid

from rag import load_documents

TEMP_FOLDER = "temp_db"


def upload_temp_document(file_path):

    session_id = str(uuid.uuid4())

    session_path = os.path.join(TEMP_FOLDER, session_id)

    os.makedirs(session_path, exist_ok=True)

    vector_db = load_documents(file_path, session_path)

    return session_id, vector_db


def delete_session(session_id):

    session_path = os.path.join(TEMP_FOLDER, session_id)

    if os.path.exists(session_path):
        shutil.rmtree(session_path)

    print("Temporary knowledge deleted")