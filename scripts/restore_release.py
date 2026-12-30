"""Restore the model from Advith's existing versioned GitHub release."""
import hashlib
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

RELEASE_URL = (
    "https://github.com/Advithg17-hub/TicketRouter/releases/download/"
    "model-v1.0.0/ticketrouter-model-v1.zip"
)
RELEASE_SHA256 = "a4c6630bd5db13f2bfddd6e4c0cf530cf65277e8dbf4d9cd8c9eb229386671c7"
REQUIRED = ("config.json", "model.pt", "featurizer.json")
ASSETS = REQUIRED + ("weights.npz",)

def restore_model(model_dir="models"):
    target = Path(model_dir)
    if all((target / name).is_file() for name in REQUIRED):
        print("Existing model files retained.")
        return
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        archive = Path(temp) / "model.zip"
        digest = hashlib.sha256()
        with urllib.request.urlopen(RELEASE_URL, timeout=120) as response, archive.open("wb") as output:
            while chunk := response.read(1024 * 1024):
                digest.update(chunk)
                output.write(chunk)
        if digest.hexdigest() != RELEASE_SHA256:
            raise RuntimeError("Release checksum changed. Verify the new release before using it.")
        with zipfile.ZipFile(archive) as zf:
            for name in ASSETS:
                info = zf.getinfo(name)
                if info.file_size > 150 * 1024 * 1024:
                    raise RuntimeError(f"Unexpected model artifact size: {name}")
                with zf.open(info) as source, (target / name).open("wb") as output:
                    shutil.copyfileobj(source, output)
    print("Verified and restored model-v1.0.0 from your repository.")

if __name__ == "__main__":
    restore_model()
