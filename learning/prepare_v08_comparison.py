"""Connected public-model staging ONLY; does not run inference."""
import argparse, hashlib, json, re
from pathlib import Path

HERE=Path(__file__).resolve().parent
SPEC=HERE/"review_v08_comparison_preregistered_v2.json"

def file_hash(path):
    h=hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("destination",type=Path)
    p.add_argument("--preregistration",type=Path,default=SPEC)
    a=p.parse_args()
    spec=json.loads(a.preregistration.read_text())
    choice=spec["alternate"]
    if not re.fullmatch("[0-9a-f]{40}",choice["revision"]):
        raise ValueError("full publisher commit required")
    if a.destination.exists() and any(a.destination.iterdir()):
        raise ValueError("choose empty staging directory")
    a.destination.mkdir(parents=True,exist_ok=True)
    from huggingface_hub import snapshot_download
    snapshot_download(repo_id=choice["model"],revision=choice["revision"],
        allow_patterns=choice["files"],local_dir=a.destination,token=False)
    actual={p.name for p in a.destination.iterdir() if p.name!=".cache"}
    if actual!=set(choice["files"]):
        raise ValueError("unexpected or missing model staging files")
    for f in choice["files"]:
        path=a.destination/f
        if not path.is_file() or path.is_symlink():
            raise ValueError("file must be regular and local: "+f)
    manifest=dict(model=choice["model"],revision=choice["revision"],
        license_declaration=choice["license_declaration"],license_url=choice["license_url"],
        files={f:file_hash(a.destination/f) for f in choice["files"]})
    (a.destination/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps(manifest,indent=2))
if __name__=="__main__":main()
