"""Run the unchanged Review 5 scanner, with one identical historical-file scope."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'review5'))
import review5_privacy as scanner

def main():
    read=scanner.original.read_allowlist
    def scopes(path):
        entries=read(path);sealed=scanner.ROOT/'results/review6/prereg_sealed_2026-12-12.md';text=sealed.read_text();extra=[]
        for row in entries:
            if row['context'] in text:
                extra.append(dict(row,file=sealed.relative_to(scanner.ROOT).as_posix(),reason=row['reason']+'; same reviewed occurrence in the byte-identical historical snapshot'))
        assert len(extra)==1
        metadata=dict(original_scoped_entries=len(entries),additional_historical_file_scopes=len(extra),distinct_reviewed_words=len({r['word'] for r in entries+extra}),new_exempt_words=0,reason='sealed historical bytes cannot be altered; exact existing reviewed occurrence gains only an explicit file scope',historical_context_sha256=hashlib.sha256(extra[0]['context'].encode()).hexdigest())
        (Path(__file__).parent/'privacy_scope.json').write_text(json.dumps(metadata,indent=2)+'\n');return entries+extra
    scanner.original.read_allowlist=scopes
    return scanner.main()
if __name__=='__main__':raise SystemExit(main())
