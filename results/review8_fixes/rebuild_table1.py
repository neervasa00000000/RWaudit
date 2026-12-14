"""Reproduce released cells before adding C16; no rendering or name export."""
import importlib.util
import os
import sys
from pathlib import Path
import numpy as np
from r8_common import HERE, REPO, load, write, save, digest


def main():
    benchmark = REPO.parent / 'Guard/Guard_ieee'
    library = benchmark / 'ieee_access/scripts/r6lib.py'
    lists = ['census_2010', 'ssa_given', 'synthetic_full', 'arezzo_surnames']
    required = [library] + [benchmark / f'experiments/v3/fixes/spans_{name}.npz' for name in lists]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise SystemExit('Missing original benchmark inputs: ' + '; '.join(missing))
    os.environ['GUARD_REPO'] = str(benchmark)
    spec = importlib.util.spec_from_file_location('original_r6lib', library)
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    source = load(REPO / 'results/table1_cells.csv')
    expected = {(r['list_id'], r['font'], int(r['size'])): r for r in source}
    verification = []
    cells = []
    for name in lists:
        group, prior = original.load(name)
        for cell in group:
            key = (name, cell['font'], cell['size'])
            row = expected[key]
            for column in ['exact', 'padme', 'C8', 'C32', 'C64']:
                actual = original.H(original.RULES[column](cell['span']), prior)
                verification.append(dict(list_id=name, font=cell['font'], size=cell['size'],
                                         column=column, released=float(row[column]), recomputed=actual,
                                         difference=actual-float(row[column]), exact_match=actual==float(row[column])))
            cells.append((row, cell, prior))
    write(HERE / 'table1_reproduction.csv', verification)
    if not all(r['exact_match'] for r in verification):
        save(HERE / 'table1_status.json', dict(passed=False, reason='Existing columns not reproduced exactly; no C16 written'))
        raise SystemExit('Existing benchmark columns differ; see table1_reproduction.csv. C16 not written.')
    rebuilt = []
    for row, cell, prior in cells:
        rebuilt.append(dict(row, C16=original.H(original.published_width(cell['span'], 16), prior)))
    write(HERE / 'table1_cells_with_C16.csv', rebuilt)
    populations = []
    for name in ['all', *lists]:
        for fonts in ['six_fonts', 'five_proportional_fonts']:
            for size in ['all_sizes', 12, 16, 24]:
                group = [r for r in rebuilt if (name=='all' or r['list_id']==name)
                         and (fonts=='six_fonts' or r['font']!='LiberationMono')
                         and (size=='all_sizes' or int(r['size'])==size)]
                exact = float(np.mean([float(r['exact']) for r in group]))
                bits = float(np.mean([float(r['C16']) for r in group]))
                populations.append(dict(list_id=name, fonts=fonts, size=size, n=len(group),
                                        exact_mean_bits=exact, C16_mean_bits=bits,
                                        percent_removed_from_mean=100*(1-bits/exact),
                                        mean_cell_percent_removed=float(np.mean([100*(1-float(r['C16'])/float(r['exact'])) for r in group]))))
    write(HERE / 'table1_population_means.csv', populations)
    comparisons = []
    census = next(r for r in populations if r['list_id']=='census_2010' and r['fonts']=='six_fonts' and r['size']=='all_sizes')
    for metric, claim, actual in [('mean_bits',1.967,census['C16_mean_bits']),
                                  ('percent_removed',62.8,census['percent_removed_from_mean'])]:
        comparisons.append(dict(claim=metric, paper_value=claim, recomputed=actual,
                                difference=actual-claim, population='census_2010, six fonts, three sizes',
                                source='table1_population_means.csv'))
    for fonts, claim in [('five_proportional_fonts',1.865),('six_fonts',1.872)]:
        # Report every plausible population, without selecting a match post hoc.
        for row in populations:
            if row['fonts']==fonts:
                comparisons.append(dict(claim=fonts+'_mean_bits',paper_value=claim,recomputed=row['C16_mean_bits'],
                                        difference=row['C16_mean_bits']-claim,
                                        population=f"{row['list_id']}, {fonts}, {row['size']}",source='table1_population_means.csv'))
    write(HERE / 'table1_paper_comparisons.csv', comparisons)
    save(HERE / 'table1_status.json', dict(passed=True, reproduced_cells=len(cells), existing_values_verified=len(verification),
                                         exact_matches=sum(r['exact_match'] for r in verification),
                                         C16_values=len(rebuilt), inputs=[dict(path=p.relative_to(benchmark).as_posix(),sha256=digest(p)) for p in required],
                                         method='Original r6lib H/published_width over original cached name-list spans and priors; no redraw or substitutes',
                                         manuscript_mapping='C16 is the fixed 16-pixel class; it equals 1 em only at 16-pixel font size. Other sizes retained for exact original population comparison.'))
    print('Benchmark PASS',len(cells),'cells; existing values exact',len(verification),'; C16 written',flush=True)


if __name__=='__main__':
    main()
