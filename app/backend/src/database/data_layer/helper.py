from pathlib import Path
import os

def get_path(path, filename, storage_path=None) -> Path:
    if storage_path is None:
        storage_path = Path(__file__).parent.parent / "storage"
    file_path: Path = storage_path / path / filename
    file_path.parent.mkdir(parents=True, exist_ok=True)
    return file_path

def scan_files(root_dirctory: str = None, category_path:str = None):
    if root_dirctory is None:
        root_dirctory = Path(__file__).parent.parent / "storage" / "articles"

    if category_path is not None and len(category_path) > 0:
        root_dirctory = root_dirctory / category_path
        
    if not (os.path.isdir(root_dirctory) and os.path.exists(root_dirctory)):
        return []
    
    for current_path, sub_dirs, files in os.walk(root_dirctory):
        if current_path != root_dirctory:
            path = root_dirctory / current_path
            path_key = current_path.replace(str(root_dirctory), "").replace("\\", "/")
        else:
            path = root_dirctory
            path_key = ""
        yield (path, path_key, files)