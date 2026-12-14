"""Compatibility command for the current rebuilt canonical G1 D4.

The superseded implementation is in Git commit 97cbcff. This command cannot
restore its obsolete rates. Correction JSON/audit records describe past work.
"""
import sys
from pathlib import Path
from refusal_aware_rebuilt import main

if __name__ == '__main__':
    if len(sys.argv)==1:
        sys.argv.extend(['--out',str(Path(__file__).resolve().parent)])
    main()
