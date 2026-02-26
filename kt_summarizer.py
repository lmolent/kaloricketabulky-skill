# /// script
# dependencies = []
# ///

import re
import argparse
import os
from datetime import datetime

LANGUAGES = {
    'sk': {
        'energy': 'Energia', 'protein': 'Bielkoviny', 'carbs': 'Sacharidy', 'fat': 'Tuky', 'fiber': 'Vláknina',
        'water': 'Voda', 'weight': 'Hmotnosť', 'date': 'Dátum', 'avg': 'PRIEMER', 'total': 'CELKOVO', 'diary_for': 'Jedálniček pre'
    },
    'cs': {
        'energy': 'Energie', 'protein': 'Bílkoviny', 'carbs': 'Sacharidy', 'fat': 'Tuky', 'fiber': 'Vláknina',
        'water': 'Voda', 'weight': 'Hmotnost', 'date': 'Datum', 'avg': 'PRŮMĚR', 'total': 'CELKEM', 'diary_for': 'Jídelníček pro'
    },
    'en': {
        'energy': 'Energy', 'protein': 'Protein', 'carbs': 'Carbohydrates', 'fat': 'Fat', 'fiber': 'Fiber',
        'water': 'Water', 'weight': 'Weight', 'date': 'Date', 'avg': 'AVERAGE', 'total': 'TOTAL', 'diary_for': 'Diary for'
    }
}

def parse_md_file(file_path, lang='sk'):
    t = LANGUAGES.get(lang, LANGUAGES['sk'])
    with open(file_path, 'r', encoding='utf-8') as f: content = f.read()

    def get_val(key, suffix=''):
        pattern = fr'\*\*{t[key]}:\*\* ([\d, \xa0.]+) {suffix}'
        m = re.search(pattern, content)
        if not m: return 0.0
        return float(m.group(1).replace('\xa0', '').replace(' ', '').replace(',', '.'))

    date_m = re.search(fr'# (?:{t["diary_for"]}|Jedálniček pre) ([\d.-]+)', content)
    
    return {
        'date': date_m.group(1) if date_m else os.path.basename(file_path),
        'energy': get_val('energy'),
        'water': get_val('water'),
        'weight': get_val('weight', 'kg') or None,
        'protein': get_val('protein', 'g'),
        'carbs': get_val('carbs', 'g'),
        'fat': get_val('fat', 'g'),
        'fiber': get_val('fiber', 'g')
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('files', nargs='+')
    parser.add_argument('--lang', type=str, choices=['sk', 'cs', 'en'], default='sk')
    args = parser.parse_args()
    t = LANGUAGES[args.lang]

    results = []
    for p in args.files:
        if os.path.isfile(p): results.append(parse_md_file(p, args.lang))
        elif os.path.isdir(p):
            for f in sorted(os.listdir(p)):
                if f.endswith('.md'): results.append(parse_md_file(os.path.join(p, f), args.lang))

    if not results: return

    fmt = f"{t['date']:<12} | {t['energy']:<8} | {t['protein']:<10} | {t['carbs']:<9} | {t['fat']:<6} | {t['fiber']:<8} | {t['water']:<5} | {t['weight']:<5}"
    print(fmt); print("-" * len(fmt))
    
    sums = {'e':0, 'p':0, 'c':0, 'f':0, 'fi':0, 'w':0, 'wt':[]}
    for r in results:
        wt_s = f"{r['weight']}" if r['weight'] else "-"
        print(f"{r['date']:<12} | {r['energy']:<8.1f} | {r['protein']:<10.1f} | {r['carbs']:<9.1f} | {r['fat']:<6.1f} | {r['fiber']:<8.1f} | {r['water']:<5.1f} | {wt_s:<5}")
        sums['e']+=r['energy']; sums['p']+=r['protein']; sums['c']+=r['carbs']; sums['f']+=r['fat']; sums['fi']+=r['fiber']; sums['w']+=r['water']
        if r['weight']: sums['wt'].append(r['weight'])

    n = len(results)
    avg_wt = sum(sums['wt'])/len(sums['wt']) if sums['wt'] else 0
    print("-" * len(fmt))
    print(f"{t['avg']:<12} | {sums['e']/n:<8.1f} | {sums['p']/n:<10.1f} | {sums['c']/n:<9.1f} | {sums['f']/n:<6.1f} | {sums['fi']/n:<8.1f} | {sums['w']/n:<5.1f} | {avg_wt:<5.1f}")
    print(f"{t['total']:<12} | {sums['e']:<8.1f} | {sums['p']:<10.1f} | {sums['c']:<9.1f} | {sums['f']:<6.1f} | {sums['fi']:<8.1f} | {sums['w']:<5.1f} | -")

if __name__ == "__main__": main()
