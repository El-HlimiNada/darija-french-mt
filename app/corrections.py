"""Save the corrections that visitors choose to send, one small file each, in a private Hugging Face dataset."""
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

MAX_CHARS = 400


def make_record(source, output, correction, to_french):
    clean = [" ".join(str(t or "").split())[:MAX_CHARS] for t in (source, output, correction)]
    if not clean[0] or not clean[2] or clean[1] == clean[2]:
        return None
    return {"source": clean[0], "model_output": clean[1], "correction": clean[2],
            "direction": "darija->french" if to_french else "french->darija",
            "date": datetime.now(timezone.utc).strftime("%Y-%m-%d")}


class CorrectionStore:
    def __init__(self, repo="", token=""):
        self.repo, self.token = repo, token
        self.folder = os.environ.get("CORRECTIONS_DIR")     # only for local tests

    @property
    def ready(self):
        return bool(self.folder or (self.repo and self.token))

    def save(self, record):
        name = f"{record['date']}-{uuid.uuid4().hex[:12]}.json"
        content = json.dumps(record, ensure_ascii=False, indent=1).encode("utf-8")
        if self.folder:
            Path(self.folder, name).write_bytes(content)
            return
        from huggingface_hub import HfApi
        HfApi(token=self.token).upload_file(path_or_fileobj=content, path_in_repo=f"new/{name}", repo_id=self.repo,
                                            repo_type="dataset", commit_message="New correction")
