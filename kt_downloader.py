# /// script
# dependencies = [
#   "requests",
#   "python-dotenv",
# ]
# ///

import requests
import hashlib
import json
import argparse
from datetime import datetime, timedelta
import os
import time
import random
from dotenv import load_dotenv

# Load variables from .env if it exists
load_dotenv()

LANGUAGES = {
    'sk': {
        'energy': 'Energia', 'protein': 'Bielkoviny', 'carbs': 'Sacharidy', 'fat': 'Tuky', 'fiber': 'Vláknina',
        'water': 'Voda', 'weight': 'Hmotnosť', 'diary_for': 'Jedálniček pre', 'no_details': 'Žiadne detailné dáta o jedlách.',
        'no_entries': 'V tento deň neboli zapísané žiadne konkrétne jedlá.', 'login_success': 'Prihlásenie úspešné.',
        'login_failed': 'Prihlásenie zlyhalo.', 'fetching': 'Sťahujem dáta pre', 'saved': 'Uložené do'
    },
    'cs': {
        'energy': 'Energie', 'protein': 'Bílkoviny', 'carbs': 'Sacharidy', 'fat': 'Tuky', 'fiber': 'Vláknina',
        'water': 'Voda', 'weight': 'Hmotnost', 'diary_for': 'Jídelníček pro', 'no_details': 'Žádná detailní data o jídlech.',
        'no_entries': 'V tento den nebyla zapsána žádná konkrétní jídla.', 'login_success': 'Přihlášení úspěšné.',
        'login_failed': 'Přihlášení selhalo.', 'fetching': 'Stahuji data pro', 'saved': 'Uloženo do'
    },
    'en': {
        'energy': 'Energy', 'protein': 'Protein', 'carbs': 'Carbohydrates', 'fat': 'Fat', 'fiber': 'Fiber',
        'water': 'Water', 'weight': 'Weight', 'diary_for': 'Diary for', 'no_details': 'No detailed food data available.',
        'no_entries': 'No specific foods were recorded on this day.', 'login_success': 'Login successful.',
        'login_failed': 'Login failed.', 'fetching': 'Downloading data for', 'saved': 'Saved to'
    }
}

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0"
]

class KalorickeTabulky:
    def __init__(self, email, password, lang='sk'):
        self.email = email
        self.password = password
        self.lang = lang
        self.t = LANGUAGES.get(lang, LANGUAGES['sk'])
        self.base_url = "https://www.kaloricketabulky.sk"
        self.session = requests.Session()
        self.user_agent = random.choice(USER_AGENTS)  # nosec B311
        self.session.headers.update({
            "User-Agent": self.user_agent,
            "Accept": "application/json, text/plain, */*",
            "Accept-Encoding": "identity",
            "Referer": f"{self.base_url}/login"
        })

    def login(self):
        if not self.email or not self.password: return False
        password_hash = hashlib.md5(self.password.encode('utf-8')).hexdigest()  # nosec B324
        url = f"{self.base_url}/login/create?format=json"
        self.session.get(f"{self.base_url}/login")
        time.sleep(random.uniform(0.5, 1.5))  # nosec B311
        response = self.session.post(url, json={"email": self.email, "password": password_hash})
        try:
            if response.json().get("code") == 0:
                self.session.headers.update({"Referer": f"{self.base_url}/moj-jedalnicek"})
                return True
        except (ValueError, KeyError, requests.RequestException):
            pass
        return False

    def get_summary(self, date_str):
        dot_date = datetime.strptime(date_str, '%Y-%m-%d').strftime('%d.%m.%Y')
        r = self.session.get(f"{self.base_url}/statistic/summary/{dot_date}/get?format=json")
        return r.json() if r.status_code == 200 else None

    def get_diary(self, date_str):
        dot_date = datetime.strptime(date_str, '%Y-%m-%d').strftime('%d.%m.%Y')
        r = self.session.get(f"{self.base_url}/user/diary/{dot_date}/get?format=json")
        return r.json() if r.status_code == 200 else None

    def format_to_markdown(self, diary_data, summary_data, date_str):
        t = self.t
        md = f"# {t['diary_for']} {date_str}\n\n"
        totals = {'energy': 0.0, 'protein': 0.0, 'carbs': 0.0, 'fat': 0.0, 'fiber': 0.0, 'water': 0.0, 'weight': None}
        unit = 'kcal'

        def sf(v): return float(str(v).replace(',', '.')) if v else 0.0
        if diary_data and 'data' in diary_data:
            d = diary_data['data']
            unit = d.get('energyUnit', 'kcal')
            for time_group in d.get('times', []):
                for food in time_group.get('foodstuff', []):
                    totals['energy'] += sf(food.get('energy'))
                    totals['protein'] += sf(food.get('protein'))
                    totals['carbs'] += sf(food.get('carbohydrate'))
                    totals['fat'] += sf(food.get('fat'))
                    totals['fiber'] += sf(food.get('fiber'))
            totals['water'] = sf(d.get('drinkRegime', 0))

        if summary_data and 'data' in summary_data:
            s = summary_data['data']
            if s.get('weight'): totals['weight'] = s.get('weight')
            if totals['energy'] == 0 and s.get('todayEnergy'): 
                totals['energy'] = float(str(s.get('todayEnergy')).replace('\xa0', '').replace(',', '.'))

        md += f"**{t['energy']}:** {totals['energy']:.1f} {unit}\n"
        md += f"**{t['protein']}:** {totals['protein']:.1f} g\n"
        md += f"**{t['carbs']}:** {totals['carbs']:.1f} g\n"
        md += f"**{t['fat']}:** {totals['fat']:.1f} g\n"
        md += f"**{t['fiber']}:** {totals['fiber']:.1f} g\n"
        md += f"**{t['water']}:** {totals['water']:.1f} l\n"
        md += f"**{t['weight']}:** {totals['weight'] if totals['weight'] else '-'} kg\n\n"

        if diary_data and 'data' in diary_data:
            for tg in diary_data['data'].get('times', []):
                foods = tg.get('foodstuff', [])
                if not foods: continue
                md += f"## {tg.get('title')}\n"
                for f in foods:
                    md += f"- **{f.get('title')}**: {f.get('unit')} ({f.get('energy', 0)} {unit})\n"
                    nut = [f"{t['protein']}: {f.get('protein')}g", f"{t['carbs']}: {f.get('carbohydrate')}g", 
                           f"{t['fat']}: {f.get('fat')}g", f"{t['fiber']}: {f.get('fiber')}g"]
                    md += f"  ({', '.join(nut)})\n"
                md += "\n"
        else: md += f"{t['no_details']}\n"
        return md

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--days', type=int, default=1)
    parser.add_argument('--date', type=str)
    parser.add_argument('--output-dir', type=str, default='foods')
    parser.add_argument('--email', type=str)
    parser.add_argument('--password', type=str)
    parser.add_argument('--lang', type=str, choices=['sk', 'cs', 'en'], default='sk')
    parser.add_argument('--shuffle', action='store_true')
    args = parser.parse_args()
    
    abs_out = os.path.abspath(args.output_dir)
    if abs_out.startswith('/etc') or abs_out == '/': return

    email, password = args.email or os.getenv("KT_EMAIL"), args.password or os.getenv("KT_PASSWORD")
    kt = KalorickeTabulky(email, password, args.lang)
    t = kt.t
    
    print(f"[{args.lang.upper()}] {t['fetching']}...")
    if not kt.login():
        print(t['login_failed'])
        return

    dates = [args.date] if args.date else [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(args.days)]
    if args.shuffle: random.shuffle(dates)
    if not os.path.exists(args.output_dir): os.makedirs(args.output_dir)

    for d_str in dates:
        print(f"{t['fetching']} {d_str}...")
        summary, diary = kt.get_summary(d_str), kt.get_diary(d_str)
        md = kt.format_to_markdown(diary, summary, d_str)
        f_path = os.path.join(args.output_dir, f"{d_str}.md")
        with open(f_path, "w", encoding="utf-8") as f: f.write(md)
        print(f"{t['saved']} {f_path}")
        time.sleep(random.uniform(1.0, 2.5))  # nosec B311

if __name__ == "__main__": main()
