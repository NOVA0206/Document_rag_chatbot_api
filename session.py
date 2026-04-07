import os
import shutil
import uuid
import time

TEMP_DIR = "temp_sessions"


def create_session():

    session_id = str(uuid.uuid4())

    session_path = os.path.join(TEMP_DIR, session_id)

    os.makedirs(session_path, exist_ok=True)

    return session_id, session_path

def delete_session(session_id):

    session_path = os.path.join(TEMP_DIR, session_id)

    if os.path.exists(session_path):

        # Try multiple times (Windows fix)
        for _ in range(5):
            try:
                shutil.rmtree(session_path)
                break
            except Exception:
                time.sleep(1)

        if os.path.exists(session_path):
            print("Warning: Session folder not fully deleted")
        else:
            print("Session folder deleted")