"""Resume unfinished tasks with equivalent diagnostics and pure rule caching."""
import run
from fast_verify import compare_outside_fast
import fast_rules
fast_rules.install()
run.compare_outside=compare_outside_fast
if __name__=='__main__':run.main()
