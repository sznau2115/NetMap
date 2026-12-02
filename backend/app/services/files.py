from pathlib import Path

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

def delete_plan_file(plan_image: str | None):
    """ Usuowam plik z planu"""
    if not plan_image:
        return

    file_path = UPLOAD_DIR / Path(plan_image).name

    try:
        file_path.unlink(missing_ok=True)
    except OSError:
        pass