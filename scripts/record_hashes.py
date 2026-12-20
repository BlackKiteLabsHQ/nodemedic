"""Record SHA-256 hashes of wheel and sdist artifacts in dist/ to stdout."""
import hashlib
import pathlib

for pattern in ("*.whl", "*.tar.gz"):
    for f in sorted(pathlib.Path("dist").glob(pattern)):
        h = hashlib.sha256()
        with open(f, "rb") as fh:
            for chunk in iter(lambda: fh.read(8192), b""):
                h.update(chunk)
        print(f"{h.hexdigest()}  {f.name}")
