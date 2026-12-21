"""Regenerate the printable data tables. Use --check for a read-only check."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify


def tex_triplet(row):
    return '(' + ','.join(map(str, row)) + ')'


def lean_data(data, lengths):
    """Visible Lean constants. The tests compare these with the checked source."""
    out = []
    for q in sorted(verify.PRODUCTS):
        for name, side in zip('AB', data['products'][str(q)]):
            out.append(f'def {name}{q} : Side := ⟨{side["triples"]}, [')
            rows = []
            for k, *ops in side['groups']:
                marks = ['none' if x == '*' else f'some ({x})' for x in ops]
                rows.append(f'  ({k}, [' + ', '.join(marks) + '])')
            out.append(',\n'.join(rows) + ']⟩\n')
    for q in sorted(set(verify.LEVELS) - verify.PRODUCTS):
        n, w = data['short'][str(q)]
        out.append(f'def g{q} : Nat × List Nat := ({n}, {w})')
    out.append('')
    for q in sorted(verify.LEVELS):
        n, w = lengths[str(q)]
        out.append(f'def a{q} : Nat × List Nat := ({n}, {w})')
    return '\n'.join(out) + '\n'


def print_tables(data):
    raw = []
    summary = []
    for q in sorted(verify.PRODUCTS):
        _, _, info = verify.witness(data, q)
        if q == 52:
            raw.append(r'\clearpage\subsection*{Incidence rows, continued}')
            raw.append(r'The notation is the same as on the previous page. Negative orders indicate poles.')
        raw.append(r'\par\bigskip\noindent')
        for j, name in enumerate('AB'):
            case = data['products'][str(q)][j]
            stats = info[j]
            label = str(q) + name
            tr = r'\,'.join(tex_triplet(t) for t in case['triples'])
            summary.append(r'%s & \multicolumn{2}{l}{\(%s\)} & \(%s\) & %d & %d & %d \\' %
                           (label, tr, tex_triplet(stats['degrees']), stats['sheets'],
                            stats['margin'], stats['components']))
            raw.append(r'\begin{minipage}[t]{.48\textwidth}\centering\small\renewcommand{\arraystretch}{1.15}')
            raw.append(r'\begin{tabular*}{.96\linewidth}{@{\extracolsep{\fill}}rrrrrr@{}}\toprule')
            raw.append(r'\multicolumn{1}{l}{\color{accent}\bfseries %s}&\multicolumn{3}{c}{Incidence}&\multicolumn{2}{r}{Weight}\\' % label)
            raw.append(r'\(k\) & \(s_1\)&\(s_2\)&\(s_3\)&\(W_x\)&gcd\\\midrule')
            for row, (_, w, g) in zip(case['groups'], stats['weights']):
                raw.append(' & '.join(r'\(%s\)' % z for z in row + [w, g]) + r'\\')
            raw.append(r'\bottomrule\end{tabular*}\end{minipage}' + (r'\hfill%' if j == 0 else r'\par'))
    def numbers(row):
        return r'\(' + ','.join(map(str, row)) + r'\)'

    def macro(name, rows):
        return '\\newcommand{\\' + name + '}{%' + '\n' + '\n'.join(rows) + '}\n'

    short, ages, lengths = [], [], []
    reps = verify.read_json(verify.DEFAULT.with_name('lengths.json'))
    verify.require(set(reps) == set(map(str, verify.LEVELS)), 'Length table levels')
    for q in sorted(verify.LEVELS):
        n, w, info = verify.witness(data, q)
        counts = verify.rectangles(q, verify.lower(q, n, w))
        if info:
            units = [u for u, age in zip(verify.units(q), info[0]['ages']) if age == 4]
            ages.append(r'%d&%s&%s\\' % (q, numbers(units), numbers(counts)))
        else:
            short.append(r'%d&%d&%s&%s\\' % (q, n, numbers(w), numbers(counts)))
    for key, (n, w) in sorted(reps.items(), key=lambda item: (len(item[1][1]), int(item[0]))):
        verify.balance(n, w)
        lengths.append(r'%s&%d&%d&%s\\' % (key, len(w), n, numbers(w)))
    return {'triples.tex': macro('TripleRows', summary),
            'incidences.tex': '\n'.join(raw) + '\n',
            'word_tables.tex': (macro('ShortRows', short) + macro('AgeRows', ages)
                                + macro('LengthRows', lengths))}


if __name__ == '__main__':
    source = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail if a table is out of date')
    args = parser.parse_args()
    for name, text in print_tables(verify.read_data()).items():
        file = source / name
        if args.check:
            verify.require(file.read_text(encoding='utf8') == text, f'Out-of-date table: {name}')
        else:
            file.write_text(text, encoding='utf8')
    print('PASS: all five printed data tables match the JSON files.')
