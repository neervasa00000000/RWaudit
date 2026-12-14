"""Current root and nested manifests; private/Git-ignored inputs never included."""
import hashlib
import os
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]


def main():
    names=subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard'],cwd=ROOT).split(b'\0')
    paths=sorted({ROOT/os.fsdecode(name) for name in names if name})
    paths=[p for p in paths if p.is_file()]
    assert not any('data_raw' in p.relative_to(ROOT).parts for p in paths)
    assert not any(p.suffix.lower() in {'.pdf','.png','.ttf','.otf','.npy','.npz','.bin'} for p in paths)
    nested=ROOT/'results/review7/SHA256SUMS'
    members=[p for p in paths if p!=nested and nested.parent in p.parents]
    def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    nested.write_text(''.join(digest(p)+'  '+os.path.relpath(p,nested.parent)+'\n' for p in members))
    root=ROOT/'SHA256SUMS'
    members=[p for p in paths if p!=root]
    root.write_text(''.join(digest(p)+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in members))
    print('Manifest entries: root',len(members),'nested',len(nested.read_text().splitlines()))


if __name__=='__main__':main()
