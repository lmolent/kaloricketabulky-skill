# Skill: Kalorické Tabuľky Data Extraction & Analysis

This skill enables automated extraction of nutritional data from the Kalorické Tabuľky application (kaloricketabulky.sk / kaloricketabulky.cz) and provides tools for data analysis and summarization.

## 📋 Overview

The skill consists of two primary Python scripts:
1. `kt_downloader.py`: Authenticates and downloads food, water, and weight logs for specific days, saving them as Markdown files.
2. `kt_summarizer.py`: Parses the generated Markdown files to create comprehensive summary tables with averages and totals.

## 🛠 Requirements

- **Python 3.10+**
- **uv** (highly recommended for package management and execution)
- **Libraries**: `requests`, `python-dotenv`

## ⚙️ Configuration

Before use, create a `.env` file in the project root with the following variables:

```env
KT_EMAIL=your@email.com
KT_PASSWORD=your_password
```

## 🚀 Usage

### 1. Data Extraction (`kt_downloader.py`)

Logs in the user and downloads daily records.

**Using uv (Recommended):**
```bash
# Run downloader directly (uv handles dependencies automatically)
uv run kt_downloader.py --days 7
```

**Standard Python:**
```bash
# Install dependencies
pip install -r requirements.txt

# Run downloader
python3 kt_downloader.py --days 7
```

**Parameters:**
- `--days <number>`: Number of days to go back (including today). Default: 1.
- `--date <YYYY-MM-DD>`: Download data for a specific date only.
- `--output-dir <path>`: Directory where MD files will be saved. Default: `foods`.
- `--email <email>`: Email address (overrides `.env`).
- `--password <password>`: Password (overrides `.env`).
- `--lang <sk|cs|en>`: Language for the generated Markdown reports. Default: `sk`.
- `--shuffle`: Randomizes download order and adds jitter to avoid bot detection.

**Examples:**
```bash
# Download the last 7 days of data
uv run kt_downloader.py --days 7

# Download a specific date for a specific user into a custom directory
uv run kt_downloader.py --date 2026-02-22 --email "user@example.com" --password "secret" --output-dir "reports/user1"
```

### 2. Data Summarization (`kt_summarizer.py`)

Analyzes generated MD files and calculates averages and totals.

**Using uv:**
```bash
uv run kt_summarizer.py foods/
```

**Standard Python:**
```bash
python3 kt_summarizer.py foods/
```

**Parameters:**
- `files/dirs`: List of Markdown files or directories containing them.
- `--lang <sk|cs|en>`: Language of the source Markdown files (must match extraction language). Default: `sk`.

**Examples:**
```bash
# Summarize all files in the 'foods' directory
uv run kt_summarizer.py foods/

# Summarize specific files in English
uv run kt_summarizer.py 2026-02-22.md 2026-02-23.md --lang en
```

## 🤖 Instructions for Agents (OpenClaw / ClawHub)

This skill is designed for multi-agent environments. To prevent collisions:

1.  **Execution with uv**: Prefer using `uv run <script>` as it ensures a clean execution environment.
2.  **Credential Isolation**: Always use `--email` and `--password` flags when calling `kt_downloader.py` to avoid shared state in `.env`.
3.  **Unique Output Paths**: Assign a unique `--output-dir` for each user or session (e.g., `tmp/user_123`).
4.  **Language Consistency**: Ensure the `--lang` parameter in `kt_summarizer.py` matches the one used during extraction.

### 🔍 Terms Mapping (SK/CS to EN)
Use this mapping to interpret localized reports:

**Nutrients:**
- **Energia / Energie**: Energy (kcal)
- **Bielkoviny / Bílkoviny**: Proteins (g)
- **Sacharidy**: Carbohydrates (g)
- **Tuky**: Fats (g)
- **Vláknina**: Fiber (g)
- **Voda**: Water (l)
- **Hmotnosť / Hmotnost**: Body Weight (kg)

**Meal Times:**
- **Raňajky / Snídaně**: Breakfast
- **Desiata / Svačina (morning)**: Morning Snack / Brunch
- **Obed / Oběd**: Lunch
- **Olovrant / Svačina (afternoon)**: Afternoon Snack
- **Večera / Večeře**: Dinner
- **Druhá večera / Druhá večeře**: Late Dinner / Second Dinner

## 📊 Output Format

Markdown files include:
- **Header**: Recalculated daily totals for all nutrients.
- **Detailed Log**: Itemized list of foods grouped by time (Breakfast, Lunch, etc.) with individual nutritional values.

Summarization output:
- Daily values for each processed day.
- **AVERAGE**: Mean daily values for the selected period.
- **TOTAL**: Sum of values for the entire period.

## ⚠️ Troubleshooting

- **Login failed**: Verify credentials in `.env` or CLI arguments. Passwords are sent securely as MD5 hashes.
- **404 Not Found**: The script automatically tries `.sk` and `.cz` domains. Ensure the date format is correct.
- **Bot Detection**: If blocked, use the `--shuffle` flag and ensure requests are not fired at high frequency.
