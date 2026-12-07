"""Data and recommendation logic for the Sleep & Shift Companion prototype."""
from __future__ import annotations

import csv
import io
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / 'sleep_shift_companion.sqlite3'

SOURCES = {
    'Mayo Clinic': 'https://www.mayoclinic.org/healthy-lifestyle/adult-health/in-depth/sleep/art-20048379',
    'National Sleep Foundation': 'https://www.thensf.org/sleep-tips/',
    'Caruso (2014)': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4629843/',
    'Healthcare fatigue audit (2025)': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC12619980/',
}


def connection(db_path: Path | str = DB_PATH):
    con = sqlite3.connect(str(db_path))
    con.row_factory = sqlite3.Row
    return con


def init_db(db_path: Path | str = DB_PATH):
    with connection(db_path) as con:
        con.execute('''CREATE TABLE IF NOT EXISTS sleep_logs (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          sleep_start TEXT NOT NULL,
          sleep_end TEXT NOT NULL,
          duration_hrs REAL NOT NULL,
          restfulness INTEGER NOT NULL,
          fatigue INTEGER NOT NULL,
          shift_type TEXT NOT NULL,
          got_break TEXT NOT NULL,
          late_caffeine INTEGER NOT NULL,
          dark_room INTEGER NOT NULL,
          quiet_room INTEGER NOT NULL,
          note TEXT NOT NULL DEFAULT '',
          created_at TEXT NOT NULL
        )''')
        con.execute('CREATE INDEX IF NOT EXISTS idx_sleep_end ON sleep_logs(sleep_end)')


def validate_sleep(start: datetime, end: datetime) -> float:
    duration = (end - start).total_seconds() / 3600
    if not 0.25 <= duration <= 20:
        raise ValueError('Sleep must be between 15 minutes and 20 hours. Check the dates and times.')
    if end > datetime.now() + timedelta(minutes=10):
        raise ValueError('Wake-up time cannot be in the future.')
    return round(duration, 2)


def save_log(payload: dict, db_path: Path | str = DB_PATH):
    duration = validate_sleep(payload['start'], payload['end'])
    with connection(db_path) as con:
        con.execute('''INSERT INTO sleep_logs (
          sleep_start,sleep_end,duration_hrs,restfulness,fatigue,shift_type,got_break,
          late_caffeine,dark_room,quiet_room,note,created_at
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''', (
          payload['start'].isoformat(timespec='minutes'), payload['end'].isoformat(timespec='minutes'), duration,
          payload['restfulness'], payload['fatigue'], payload['shift_type'], payload['got_break'],
          int(payload['late_caffeine']), int(payload['dark_room']), int(payload['quiet_room']),
          payload.get('note','').strip()[:1000], datetime.now().isoformat(timespec='seconds')
        ))


def fetch_logs(db_path: Path | str = DB_PATH):
    with connection(db_path) as con:
        return [dict(row) for row in con.execute('SELECT * FROM sleep_logs ORDER BY sleep_end DESC, id DESC')]


def delete_log(row_id: int, db_path: Path | str = DB_PATH):
    with connection(db_path) as con:
        con.execute('DELETE FROM sleep_logs WHERE id=?', (row_id,))


def clear_logs(db_path: Path | str = DB_PATH):
    with connection(db_path) as con:
        con.execute('DELETE FROM sleep_logs')


def export_csv(rows):
    if not rows:
        return ''
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def recommendations(rows: list[dict]) -> list[dict]:
    """Transparent, non-diagnostic rule-based sleep education suggestions."""
    if not rows:
        return [dict(title='Start with a sleep log', body='Track when you fall asleep, when you wake up, and how rested you feel. Over time, look for patterns instead of focusing on one night.', source='Mayo Clinic')]
    recent = rows[:min(7, len(rows))]
    average = sum(r['duration_hrs'] for r in recent) / len(recent)
    suggestions = []
    if average < 7:
        suggestions.append(dict(title='Protect more time for sleep',body=f'Your last {len(recent)} entries average {average:.1f} hours of sleep. Most adults need at least 7 hours. See whether your schedule gives you enough opportunity to rest.',source='Mayo Clinic'))
    if any(r['shift_type'] in ('Night shift','Rotating shift') for r in recent):
        suggestions.append(dict(title='Plan around night shifts',body='Night work can make sleep harder. Plan a dark, cool, quiet sleep space, and discuss limited recovery time with your supervisor. The aim is to support rest, not blame the worker.',source='Caruso (2014)'))
    if sum(r['late_caffeine'] for r in recent) >= 2:
        suggestions.append(dict(title='Look at caffeine timing',body='You logged caffeine close to sleep more than once. Caffeine can keep affecting sleep for hours, so consider moving it earlier relative to your planned bedtime.',source='Mayo Clinic'))
    if sum(not r['dark_room'] or not r['quiet_room'] for r in recent) >= 2:
        suggestions.append(dict(title='Make the sleep space work for you',body='Consider blackout curtains, an eye mask, earplugs, or white noise to help your bedroom stay dark and quiet—especially if you sleep during the day.',source='National Sleep Foundation'))
    if sum(r['fatigue'] >= 4 for r in recent) >= 2:
        suggestions.append(dict(title='Take high fatigue seriously',body='You reported strong fatigue more than once. This log cannot tell whether you are fit for duty. If fatigue affects patient safety, follow workplace procedures, tell your supervisor, and ask for support.',source='Healthcare fatigue audit (2025)'))
    if any(r['got_break'] == 'No' for r in recent):
        suggestions.append(dict(title='Breaks are a workplace issue too',body='You logged at least one shift without a break. Think about whether staffing or scheduling is limiting recovery opportunities, and raise the concern through appropriate workplace channels.',source='Caruso (2014)'))
    if not suggestions:
        suggestions.append(dict(title='Keep an eye on your routine',body='Your recent entries do not trigger a specific suggestion. A fairly consistent sleep schedule and relaxing wind-down routine can still help when your shifts allow it.',source='National Sleep Foundation'))
    return suggestions[:5]


def demo_rows():
    """Clearly labeled fictional entries for class demos only."""
    now = datetime.now().replace(hour=7, minute=0, second=0, microsecond=0)
    if now > datetime.now():
        now -= timedelta(days=1)
    out = []
    durations = [6.3, 7.1, 5.7, 6.8, 7.6, 5.9, 6.5, 7.4, 6.0, 7.2]
    shifts = ['Day shift','Night shift','Night shift','Off day','Off day','Rotating shift','Day shift','Day shift','Night shift','Off day']
    for i in range(10):
        wake = now - timedelta(days=9-i)
        if shifts[i] == 'Night shift':
            wake = wake.replace(hour=17)
        start = wake - timedelta(hours=durations[i])
        out.append(dict(start=start,end=wake,restfulness=max(1,min(5,round(durations[i]-3))),fatigue=4 if durations[i] < 6.5 else 2,shift_type=shifts[i],got_break='No' if i in (1,2,8) else 'Yes',late_caffeine=i in (2,8),dark_room=i not in (1,8),quiet_room=i not in (2,6),note='Fictional class demo entry'))
    return out
