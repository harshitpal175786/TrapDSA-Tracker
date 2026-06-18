import os
import json
import argparse
import subprocess
from pathlib import Path
from datetime import date, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse


# Paths
SCRIPT_DIR = Path(__file__).resolve().parent
DSA_DIR = SCRIPT_DIR / "dsa"
TRACKER_FILE = DSA_DIR / "tracker.json"
NOTES_DIR = DSA_DIR / "notes"
THEORY_DIR = DSA_DIR / "theory"
SOLUTIONS_DIR = DSA_DIR / "solutions"

INTERVALS = [1, 3, 7, 21]

TRAP_TEMPLATE = """# {title}
**Track:** {track_name}
**ID:** {id}
**Topic:** {topic}
**Pattern:** {pattern}
**Date Added:** {date}

---

## 🧪 TRAP Method

### T - Test (Active Recall)
*Before writing any code, explain the core logic/approach in plain English:*
- 

### R - Associate (Connection)
*Which known pattern does this problem map to? (e.g., Sliding Window, Two Pointers, etc.)*
- 

### A - Perform (Edge Cases)
*Answer "what-if" stress-test questions (empty input, negative numbers, duplicates, single element, etc.):*
- 

### P - Retain (Review Schedule)
*Managed by dsa_init.py*
- Next Review: {next_review}
"""

def load_json(path):
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {"problems": [], "activity_log": []}
    return {"problems": [], "activity_log": []}

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def initialize_tracker():
    """Initializes the tracker.json from static data files if not already present."""
    if TRACKER_FILE.exists():
        return
        
    DSA_DIR.mkdir(parents=True, exist_ok=True)
    problems = []
    
    # Try to load roadmap.json
    roadmap_path = SCRIPT_DIR / "data" / "roadmap.json"
    if roadmap_path.exists():
        with open(roadmap_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                for p in data:
                    problems.append({
                        "id": p["id"],
                        "title": p["title"],
                        "topic": p.get("topic", "N/A"),
                        "difficulty": p.get("difficulty", "N/A"),
                        "pattern": p.get("pattern", "N/A"),
                        "track": "r",
                        "status": "not started",
                        "rating_history": [],
                        "last_solved": None,
                        "next_review": None,
                        "interval_step": 0
                    })
            except Exception as e:
                print(f"⚠️ Warning: Failed to parse roadmap.json: {e}")
                
    # Try to load striver.json
    striver_path = SCRIPT_DIR / "data" / "striver.json"
    if striver_path.exists():
        with open(striver_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                for p in data:
                    problems.append({
                        "id": p["id"],
                        "title": p["title"],
                        "topic": p.get("topic", "N/A"),
                        "difficulty": p.get("difficulty", "N/A"),
                        "pattern": p.get("pattern", "N/A"),
                        "track": "s",
                        "status": "not started",
                        "rating_history": [],
                        "last_solved": None,
                        "next_review": None,
                        "interval_step": 0
                    })
            except Exception as e:
                print(f"⚠️ Warning: Failed to parse striver.json: {e}")
                
    save_json(TRACKER_FILE, {"problems": problems, "activity_log": []})
    print("✅ Initialized tracker.json from roadmap and striver data files.")

def get_problem_slug(p):
    """Generates an ordered and readable slug containing the ID and slugified title."""
    title_slug = "".join(c for c in p["title"].lower().replace(" ", "_") if c.isalnum() or c == "_")
    while "__" in title_slug:
        title_slug = title_slug.replace("__", "_")
    return f"{p['id']}_{title_slug}"

def get_latest_file(directory, slug, suffix):
    """Finds the most recent file matching YYYY-MM-DD suffix inside the slug subfolder, or falls back to legacy formats."""
    prob_dir = directory / slug
    if prob_dir.exists():
        files = list(prob_dir.glob(f"*{suffix}"))
        if files:
            files.sort(key=lambda x: x.name, reverse=True) # sort by YYYY-MM-DD filename
            return files[0]
            
    # Legacy fallbacks:
    parts = slug.split("_", 1)
    if parts:
        prob_id = parts[0]
        # check legacy parent folder files:
        legacy1 = directory / f"{prob_id}{suffix}"
        if legacy1.exists():
            return legacy1
        legacy2 = list(directory.glob(f"*_{prob_id}{suffix}"))
        if legacy2:
            legacy2.sort(key=lambda x: x.name, reverse=True)
            return legacy2[0]
    return None

def add_problem(title, pattern):
    """Enables adding a custom problem to the tracker on the fly."""
    tracker = load_json(TRACKER_FILE)
    
    # Generate unique user ID
    user_probs = [p for p in tracker.get("problems", []) if p["id"].startswith("u")]
    next_num = len(user_probs) + 1
    prob_id = f"u{next_num}"
    
    today = date.today()
    next_review = today + timedelta(days=1)
    today_str = str(today)
    
    p = {
        "id": prob_id,
        "title": title,
        "topic": "Custom",
        "difficulty": "Medium",
        "pattern": pattern,
        "track": "u",
        "status": "in progress",
        "last_solved": today_str,
        "next_review": str(next_review),
        "interval_step": 0,
        "rating_history": []
    }
    
    slug = get_problem_slug(p)
    
    # Create note directory & file
    prob_notes_dir = NOTES_DIR / slug
    prob_notes_dir.mkdir(parents=True, exist_ok=True)
    note_path = prob_notes_dir / f"{today_str}.md"
    
    with open(note_path, "w", encoding="utf-8") as f:
        f.write(TRAP_TEMPLATE.format(
            title=title,
            track_name="User Custom",
            id=prob_id,
            topic="Custom",
            pattern=pattern,
            date=today_str,
            next_review=str(next_review)
        ))
        
    # Create solution directory & file
    prob_sols_dir = SOLUTIONS_DIR / slug
    prob_sols_dir.mkdir(parents=True, exist_ok=True)
    sol_path = prob_sols_dir / f"{today_str}.py"
    
    with open(sol_path, "w", encoding="utf-8") as f:
        f.write(f'# Solution for {prob_id}: {title}\n')
        f.write(f'# Topic: Custom\n')
        f.write(f'# Pattern: {pattern}\n')
        f.write(f'# Date: {today_str}\n\n')
        f.write('# Write your code here\n\n')
    
    # Save to Tracker
    if "problems" not in tracker:
        tracker["problems"] = []
    tracker["problems"].append(p)
    save_json(TRACKER_FILE, tracker)
    print(f"✅ Added: {title} ({prob_id})")
    print(f"📝 TRAP Note: {note_path}")
    print(f"💻 Solution File: {sol_path}")
    print(f"📅 Reminder set for tomorrow!")

def dashboard():
    """Displays the morning dashboard focusing on revisions and current tasks."""
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    today = str(date.today())
    
    # 1. Revisions Due
    due_problems = [p for p in problems if p.get("status") == "done" and p.get("next_review") and p["next_review"] <= today]
    due_problems.sort(key=lambda x: x["next_review"]) # oldest review date first (most overdue)
    
    # Output formatting
    print("\n" + "="*50)
    print("🧠   DSA DASHBOARD — Daily Review Tracker   🧠")
    print("="*50)
    
    print("\n📅 REVISION QUEUE (Target: 2)")
    if due_problems:
        for p in due_problems[:2]:
            overdue_days = (date.today() - date.fromisoformat(p["next_review"])).days
            overdue_str = f"({overdue_days}d overdue)" if overdue_days > 0 else "(due today)"
            print(f"  - [{p['id']}] {p['title']} - Pattern: {p['pattern']} {overdue_str}")
        if len(due_problems) > 2:
            print(f"  ... and {len(due_problems) - 2} other problems are due for revision.")
    else:
        print("  ✅ All caught up! No revisions due today.")
        
    in_progress = [p for p in problems if p.get("status") == "in progress"]
    if in_progress:
        print("\n⏳ CURRENTLY IN PROGRESS")
        for p in in_progress:
            print(f"  - [{p['id']}] {p['title']}")
            
    print("\n💡 HOW TO START A NEW QUESTION:")
    print("  python3 dsa_init.py start \"Question Title\"")
    print("  *Example:* python3 dsa_init.py start \"Two Sum\"")
    print("="*50)


def start_problem(prob_id):
    """Starts a problem, setting status to 'in progress' and generating TRAP note and solution files."""
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    p = None
    
    # 1. Try to find by ID
    for item in problems:
        if item["id"].lower() == prob_id.lower():
            p = item
            break
            
    # 2. Try to find by title (case-insensitive exact match)
    if not p:
        for item in problems:
            if item["title"].lower() == prob_id.lower():
                p = item
                prob_id = item["id"]
                break
                
    # 3. Try to find by title (case-insensitive substring match)
    if not p:
        matches = [item for item in problems if prob_id.lower() in item["title"].lower()]
        if len(matches) == 1:
            p = matches[0]
            prob_id = p["id"]
            print(f"ℹ️ Matched '{prob_id}' to problem: {p['title']}")
        elif len(matches) > 1:
            print(f"❓ Multiple matches found for '{prob_id}':")
            for m in matches[:5]:
                print(f"  - [{m['id']}] {m['title']}")
            print("Please specify the exact ID or title.")
            return
            
    # 4. Create a new custom problem if not found
    if not p:
        print(f"ℹ️ Problem '{prob_id}' not found in tracker database. Creating custom problem...")
        user_probs = [item for item in problems if item["id"].startswith("u")]
        next_num = len(user_probs) + 1
        new_id = f"u{next_num}"
        
        today = date.today()
        next_review = today + timedelta(days=1)
        
        p = {
            "id": new_id,
            "title": prob_id,
            "topic": "Custom",
            "difficulty": "Medium",
            "pattern": "Custom",
            "track": "u",
            "status": "in progress",
            "last_solved": str(today),
            "next_review": str(next_review),
            "interval_step": 0,
            "rating_history": []
        }
        problems.append(p)
        save_json(TRACKER_FILE, tracker)
        prob_id = new_id
        print(f"✅ Created custom problem: {p['title']} ({prob_id})")
        
    # Start the problem
    if p["status"] == "not started":
        p["status"] = "in progress"
        save_json(TRACKER_FILE, tracker)
        print(f"🏁 Started: {p['title']} ({prob_id})")
    else:
        print(f"ℹ️ Problem {prob_id} is already '{p['status']}'.")
        
    track_name = "Roadmap" if p["track"] == "r" else "Striver" if p["track"] == "s" else "User Custom"
    today_str = str(date.today())
    slug = get_problem_slug(p)
    
    # Create TRAP note directory & template for today
    prob_notes_dir = NOTES_DIR / slug
    prob_notes_dir.mkdir(parents=True, exist_ok=True)
    note_path = prob_notes_dir / f"{today_str}.md"
    
    # Show history of past attempts if they exist
    past_notes = list(prob_notes_dir.glob("*.md"))
    if note_path in past_notes:
        past_notes.remove(note_path)
    if past_notes:
        print(f"ℹ️ Past attempts found in dsa/notes/{slug}/:")
        for pn in sorted(past_notes, key=lambda x: x.name, reverse=True):
            print(f"  - {pn.name}")
            
    if not note_path.exists():
        with open(note_path, "w", encoding="utf-8") as f:
            f.write(TRAP_TEMPLATE.format(
                title=p["title"],
                track_name=track_name,
                id=p["id"],
                topic=p.get("topic", "N/A"),
                pattern=p.get("pattern", "N/A"),
                date=today_str,
                next_review="TBD"
            ))
        print(f"📝 Created fresh TRAP Note for today: {note_path}")
    else:
        print(f"📝 TRAP Note for today exists: {note_path}")
        
    # Create Solution directory & template for today
    prob_sols_dir = SOLUTIONS_DIR / slug
    prob_sols_dir.mkdir(parents=True, exist_ok=True)
    sol_path = prob_sols_dir / f"{today_str}.py"
    if not sol_path.exists():
        with open(sol_path, "w", encoding="utf-8") as f:
            f.write(f'# Solution for {p["id"]}: {p["title"]}\n')
            f.write(f'# Topic: {p.get("topic", "N/A")}\n')
            f.write(f'# Pattern: {p.get("pattern", "N/A")}\n')
            f.write(f'# Date: {today_str}\n\n')
            f.write('# Write your code here\n\n')
        print(f"💻 Created Solution File for today: {sol_path}")
    else:
        print(f"💻 Solution File for today exists: {sol_path}")
        
    # Suggest theory guide
    pattern = p.get("pattern", "")
    if pattern:
        theory_file = None
        for name in [pattern, pattern.lower().replace(" ", "_"), pattern.lower().replace("_", "-")]:
            tp = THEORY_DIR / f"{name}.md"
            if tp.exists():
                theory_file = tp
                break
        if theory_file:
            print(f"💡 Suggested Theory Guide: {theory_file}")
            print(f"   Read guide using: python3 dsa_init.py theory {pattern}")

def complete_problem(prob_id, is_review=False):
    """Calculates spaced repetition step & next review date, updating tracker & notes."""
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    p = None
    
    # Try to resolve title/ID
    for item in problems:
        if item["id"].lower() == prob_id.lower() or item["title"].lower() == prob_id.lower():
            p = item
            prob_id = item["id"]
            break
            
    # Try substring match
    if not p:
        matches = [item for item in problems if prob_id.lower() in item["title"].lower()]
        if len(matches) == 1:
            p = matches[0]
            prob_id = p["id"]
            
    if not p:
        print(f"❌ Problem ID or title '{prob_id}' not found.")
        return
        
    p["status"] = "done"
    
    current_step = p.get("interval_step", 0)
    
    # Spaced repetition engine logic: linear progression (1 -> 3 -> 7 -> 21 days)
    new_step = min(4, current_step + 1)
        
    days = INTERVALS[new_step - 1]
    next_rev = date.today() + timedelta(days=days)
    
    p["interval_step"] = new_step
    p["last_solved"] = str(date.today())
    p["next_review"] = str(next_rev)
    
    # Record activity to the activity log for streaks
    if "activity_log" not in tracker:
        tracker["activity_log"] = []
    today_str = str(date.today())
    if today_str not in tracker["activity_log"]:
        tracker["activity_log"].append(today_str)
        
    save_json(TRACKER_FILE, tracker)
    
    slug = get_problem_slug(p)
    
    # Find today's note file first, otherwise the latest note file
    note_path = NOTES_DIR / slug / f"{today_str}.md"
    if not note_path.exists():
        note_path = get_latest_file(NOTES_DIR, slug, ".md")
        
    if note_path and note_path.exists():
        try:
            with open(note_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
            updated = False
            for i, line in enumerate(lines):
                if line.startswith("- Next Review:") or line.startswith("Next Review:"):
                    lines[i] = f"- Next Review: {p['next_review']}\n"
                    updated = True
                    break
            if not updated:
                for i, line in enumerate(lines):
                    if "Next Review:" in line:
                        lines[i] = f"- Next Review: {p['next_review']}\n"
                        break
            with open(note_path, "w", encoding="utf-8") as f:
                f.writelines(lines)
        except Exception as e:
            print(f"⚠️ Warning: Could not update next review date in TRAP note: {e}")
            
    action_str = "Reviewed" if is_review else "Solved"
    print(f"✅ {action_str}: {p['title']} ({prob_id})")
    print(f"📅 Next review: {p['next_review']} (in {days} days, step {new_step}/4)")
    
    # Check solution file location for today or latest
    sol_path = SOLUTIONS_DIR / slug / f"{today_str}.py"
    if not sol_path.exists():
        sol_path = get_latest_file(SOLUTIONS_DIR, slug, ".py")
    if sol_path and sol_path.exists():
        print(f"💻 Solution file: {sol_path}")

def note_problem(prob_id):
    """Prints note content and opens the file with the system default reader."""
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    p = None
    
    # Try to resolve title/ID
    for item in problems:
        if item["id"].lower() == prob_id.lower() or item["title"].lower() == prob_id.lower():
            p = item
            prob_id = item["id"]
            break
            
    if not p:
        # try substring match
        matches = [item for item in problems if prob_id.lower() in item["title"].lower()]
        if len(matches) == 1:
            p = matches[0]
            prob_id = p["id"]
            
    if not p:
        print(f"❌ Problem ID or title '{prob_id}' not found.")
        return
        
    slug = get_problem_slug(p)
    prob_notes_dir = NOTES_DIR / slug
    
    # Find all note files in subfolder
    note_files = []
    if prob_notes_dir.exists():
        note_files = list(prob_notes_dir.glob("*.md"))
        note_files.sort(key=lambda x: x.name, reverse=True)
        
    # Check legacy
    if not note_files:
        legacy_file = get_latest_file(NOTES_DIR, slug, ".md")
        if legacy_file:
            note_files = [legacy_file]
            
    if not note_files:
        print(f"❌ Note file not found for {prob_id}.")
        return
        
    print(f"\n📋 Attempt history for {prob_id} ({p['title']}):")
    for idx, nf in enumerate(note_files):
        status = " (Latest)" if idx == 0 else ""
        print(f"  [{idx}] {nf.name}{status}")
        
    # Print latest note
    latest_note = note_files[0]
    print(f"\n📝 Showing content of {latest_note.name}:")
    print("-" * 50)
    with open(latest_note, "r", encoding="utf-8") as f:
        print(f.read())
    print("-" * 50)
    
    # Try to open latest note file using system default editor
    try:
        if os.name == "posix":
            subprocess.run(["open", str(latest_note)], check=False)
        elif os.name == "nt":
            os.startfile(str(latest_note))
    except Exception:
        pass

def solution_problem(prob_id):
    """Prints solution content and opens the file with the system default editor."""
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    p = None
    
    # Try to resolve title/ID
    for item in problems:
        if item["id"].lower() == prob_id.lower() or item["title"].lower() == prob_id.lower():
            p = item
            prob_id = item["id"]
            break
            
    if not p:
        # substring
        matches = [item for item in problems if prob_id.lower() in item["title"].lower()]
        if len(matches) == 1:
            p = matches[0]
            prob_id = p["id"]
            
    if not p:
        print(f"❌ Problem ID or title '{prob_id}' not found.")
        return
        
    slug = get_problem_slug(p)
    prob_sols_dir = SOLUTIONS_DIR / slug
    
    # Find all solution files in subfolder
    sol_files = []
    if prob_sols_dir.exists():
        sol_files = list(prob_sols_dir.glob("*.py"))
        sol_files.sort(key=lambda x: x.name, reverse=True)
        
    # Check legacy
    if not sol_files:
        legacy_file = get_latest_file(SOLUTIONS_DIR, slug, ".py")
        if legacy_file:
            sol_files = [legacy_file]
            
    if not sol_files:
        print(f"❌ Solution file not found for {prob_id}.")
        return
        
    print(f"\n📋 Solution history for {prob_id} ({p['title']}):")
    for idx, sf in enumerate(sol_files):
        status = " (Latest)" if idx == 0 else ""
        print(f"  [{idx}] {sf.name}{status}")
        
    # Print latest solution
    latest_sol = sol_files[0]
    print(f"\n💻 Showing code from {latest_sol.name}:")
    print("-" * 50)
    with open(latest_sol, "r", encoding="utf-8") as f:
        print(f.read())
    print("-" * 50)
    
    # Try to open latest solution file using system default editor
    try:
        if os.name == "posix":
            subprocess.run(["open", str(latest_sol)], check=False)
        elif os.name == "nt":
            os.startfile(str(latest_sol))
    except Exception:
        pass

def export_problem(prob_id):
    """Prints the note in a clean Markdown block ready for copy-pasting to an AI chat."""
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    p = None
    
    # Try to resolve title/ID
    for item in problems:
        if item["id"].lower() == prob_id.lower() or item["title"].lower() == prob_id.lower():
            p = item
            prob_id = item["id"]
            break
            
    if not p:
        # substring
        matches = [item for item in problems if prob_id.lower() in item["title"].lower()]
        if len(matches) == 1:
            p = matches[0]
            prob_id = p["id"]
            
    if not p:
        print(f"❌ Problem ID or title '{prob_id}' not found.")
        return
        
    slug = get_problem_slug(p)
    latest_note = get_latest_file(NOTES_DIR, slug, ".md")
    if not latest_note:
        print(f"❌ Note file not found for {prob_id}.")
        return
        
    print(f"\n📋 Copy the block below to paste into your AI Chat (Source: {latest_note.name}):")
    print("="*60)
    with open(latest_note, "r", encoding="utf-8") as f:
        print(f.read().strip())
    print("="*60)

def list_problems(track_filter=None):
    """Lists all problems in the tracker, optionally filtered by track (r/s)."""
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    if track_filter in ["r", "s"]:
        problems = [p for p in problems if p.get("track") == track_filter]
        
    track_display = "Roadmap (r)" if track_filter == "r" else "Striver (s)" if track_filter == "s" else "All"
    print(f"\n📋 Listing {track_display} problems:")
    print(f"{'ID':<6} | {'Title':<45} | {'Status':<12} | {'Next Review':<12}")
    print("-" * 85)
    for p in problems:
        title = p["title"]
        if len(title) > 42:
            title = title[:39] + "..."
        next_rev = p.get("next_review") or "N/A"
        print(f"{p['id']:<6} | {title:<45} | {p['status']:<12} | {next_rev:<12}")

def status_stats():
    """Displays progress summary and metadata statistics."""
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    
    total = len(problems)
    if total == 0:
        print("❌ No problems loaded in the tracker.")
        return
        
    not_started = sum(1 for p in problems if p["status"] == "not started")
    in_progress = sum(1 for p in problems if p["status"] == "in progress")
    done = sum(1 for p in problems if p["status"] == "done")
    
    r_total = sum(1 for p in problems if p["track"] == "r")
    r_done = sum(1 for p in problems if p["track"] == "r" and p["status"] == "done")
    s_total = sum(1 for p in problems if p["track"] == "s")
    s_done = sum(1 for p in problems if p["track"] == "s" and p["status"] == "done")
    
    easy_total = sum(1 for p in problems if p.get("difficulty") == "Easy")
    easy_done = sum(1 for p in problems if p.get("difficulty") == "Easy" and p["status"] == "done")
    medium_total = sum(1 for p in problems if p.get("difficulty") == "Medium")
    medium_done = sum(1 for p in problems if p.get("difficulty") == "Medium" and p["status"] == "done")
    hard_total = sum(1 for p in problems if p.get("difficulty") == "Hard")
    hard_done = sum(1 for p in problems if p.get("difficulty") == "Hard" and p["status"] == "done")
    
    print("\n" + "="*50)
    print("📊   DSA PROGRESS STATISTICS   📊")
    print("="*50)
    print(f"Overall Progress: {done}/{total} solved ({done/total*100:.1f}%)")
    print(f"  - Not Started: {not_started}")
    print(f"  - In Progress: {in_progress}")
    print(f"  - Done:        {done}")
    
    print("\n🛤️  Track Breakdown:")
    print(f"  - Roadmap (r): {r_done}/{r_total} ({r_done/(r_total or 1)*100:.1f}%)")
    print(f"  - Striver (s): {s_done}/{s_total} ({s_done/(s_total or 1)*100:.1f}%)")
    
    print("\n⚡ Difficulty Breakdown:")
    print(f"  - Easy:        {easy_done}/{easy_total} ({easy_done/(easy_total or 1)*100:.1f}%)")
    print(f"  - Medium:      {medium_done}/{medium_total} ({medium_done/(medium_total or 1)*100:.1f}%)")
    print(f"  - Hard:        {hard_done}/{hard_total} ({hard_done/(hard_total or 1)*100:.1f}%)")
    print("="*50)

def theory_guide(pattern_name=None):
    """Surfaces pattern master guides from theory directory."""
    if not THEORY_DIR.exists():
        print(f"❌ Theory directory '{THEORY_DIR}' not found.")
        return
        
    if not pattern_name:
        print("\n📚 Available Theory Guides:")
        for f in sorted(THEORY_DIR.glob("*.md")):
            print(f"  - {f.stem}")
        print("\nUse 'python3 dsa_init.py theory <pattern-name>' to read a guide.")
    else:
        theory_file = None
        for name in [pattern_name, pattern_name.lower().replace(" ", "_"), pattern_name.lower().replace("_", "-")]:
            p = THEORY_DIR / f"{name}.md"
            if p.exists():
                theory_file = p
                break
                
        if theory_file:
            print(f"\n📖 Theory Guide: {theory_file.name}")
            print("="*60)
            with open(theory_file, "r", encoding="utf-8") as f:
                print(f.read())
            print("="*60)
        else:
            print(f"❌ Theory guide for '{pattern_name}' not found.")

def search_problems(query=None, pattern=None, difficulty=None):
    """Enables search across titles, notes, pattern tags, or difficulty tags."""
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    results = []
    
    query_lower = query.lower() if query else None
    pattern_lower = pattern.lower() if pattern else None
    difficulty_lower = difficulty.lower() if difficulty else None
    
    for p in problems:
        if pattern_lower and p.get("pattern", "").lower() != pattern_lower:
            continue
        if difficulty_lower and p.get("difficulty", "").lower() != difficulty_lower:
            continue
            
        if query_lower:
            in_title = query_lower in p["title"].lower()
            in_note = False
            
            slug = get_problem_slug(p)
            note_files = []
            prob_notes_dir = NOTES_DIR / slug
            if prob_notes_dir.exists():
                note_files = list(prob_notes_dir.glob("*.md"))
                
            legacy = get_latest_file(NOTES_DIR, slug, ".md")
            if legacy and legacy not in note_files:
                note_files.append(legacy)
                
            for note_path in note_files:
                try:
                    with open(note_path, "r", encoding="utf-8") as f:
                        if query_lower in f.read().lower():
                            in_note = True
                            break
                except Exception:
                    pass
            if not (in_title or in_note):
                continue
                
        results.append(p)
    return results

def show_stats():
    """Visualizes solved timelines."""
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    
    solved = [p for p in problems if p.get("status") == "done" and p.get("last_solved")]
    
    print("\n" + "="*50)
    print("📈   DSA PERFORMANCE & STATS   📈")
    print("="*50)
    print(f"Total Problems Solved: {len(solved)}")
    
    # Timeline
    date_counts = {}
    for p in solved:
        d = p["last_solved"]
        date_counts[d] = date_counts.get(d, 0) + 1
        
    print("\n📅 Solved Timeline (Recent Days of Activity):")
    sorted_dates = sorted(date_counts.keys(), reverse=True)
    if sorted_dates:
        for d in sorted_dates[:10]:
            count = date_counts[d]
            bar = "█" * count
            print(f"  {d}: {bar} ({count})")
    else:
        print("  No problems solved yet.")
    print("="*50)

def compute_streak_values(tracker):
    activity = tracker.get("activity_log", [])
    
    if not activity:
        problems = tracker.get("problems", [])
        activity = list(set(p["last_solved"] for p in problems if p.get("last_solved")))
        
    if not activity:
        return 0, 0, False
        
    solved_dates = sorted([date.fromisoformat(d) for d in activity])
    
    # Calculate best streak
    best_streak = 0
    current_seq = 0
    prev_date = None
    
    for d in solved_dates:
        if prev_date is None:
            current_seq = 1
        elif (d - prev_date).days == 1:
            current_seq += 1
        elif (d - prev_date).days > 1:
            if current_seq > best_streak:
                best_streak = current_seq
            current_seq = 1
        prev_date = d
    if current_seq > best_streak:
        best_streak = current_seq
        
    # Calculate current streak
    today = date.today()
    yesterday = today - timedelta(days=1)
    
    solved_dates_set = set(solved_dates)
    current_streak = 0
    
    if today not in solved_dates_set and yesterday not in solved_dates_set:
        current_streak = 0
    else:
        check_date = today if today in solved_dates_set else yesterday
        while check_date in solved_dates_set:
            current_streak += 1
            check_date -= timedelta(days=1)
            
    has_solved_today = today in solved_dates_set
    return current_streak, best_streak, has_solved_today

def calculate_streak():
    """Calculates and displays current and best daily streaks."""
    tracker = load_json(TRACKER_FILE)
    current_streak, best_streak, has_solved_today = compute_streak_values(tracker)
    
    print("\n" + "="*40)
    print("🔥   DSA STREAK TRACKER   🔥")
    print("="*40)
    print(f"  Current Streak: {current_streak} days")
    print(f"  Best Streak:    {best_streak} days")
    if has_solved_today:
        print("  ✅ You have solved a problem today!")
    else:
        print("  ⚠️ Solve a problem today to keep your streak going!")
    print("="*40)

def reset_problem(prob_id):
    """Resets progress of a problem in tracker.json."""
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    found = False
    
    for p in problems:
        if p["id"].lower() == prob_id.lower() or p["title"].lower() == prob_id.lower():
            p["status"] = "not started"
            p["rating_history"] = []
            p["last_solved"] = None
            p["next_review"] = None
            p["interval_step"] = 0
            save_json(TRACKER_FILE, tracker)
            print(f"✅ Reset progress for problem: {p['title']} ({p['id']})")
            found = True
            break
            
    if not found:
        print(f"❌ Problem ID or title '{prob_id}' not found.")

def get_note_data(prob_id, filename=None):
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    p = None
    for item in problems:
        if item["id"].lower() == prob_id.lower() or item["title"].lower() == prob_id.lower():
            p = item
            break
    if not p:
        matches = [item for item in problems if prob_id.lower() in item["title"].lower()]
        if len(matches) == 1:
            p = matches[0]
    if not p:
        return None
        
    slug = get_problem_slug(p)
    prob_notes_dir = NOTES_DIR / slug
    
    note_files = []
    if prob_notes_dir.exists():
        note_files = list(prob_notes_dir.glob("*.md"))
        note_files.sort(key=lambda x: x.name, reverse=True)
        
    if not note_files:
        legacy_file = get_latest_file(NOTES_DIR, slug, ".md")
        if legacy_file:
            note_files = [legacy_file]
            
    if not note_files:
        return {
            "title": p["title"],
            "latest_content": "",
            "history": []
        }
        
    history = [f.name for f in note_files]
    
    selected_file = None
    if filename:
        # Prevent path traversal
        try:
            safe_path = Path(prob_notes_dir / filename).resolve()
            if safe_path.exists() and (safe_path.parent.resolve() == prob_notes_dir.resolve() or (legacy_file and safe_path.resolve() == legacy_file.resolve())):
                selected_file = safe_path
        except Exception:
            pass
    if not selected_file:
        selected_file = note_files[0]
        
    content = ""
    try:
        with open(selected_file, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        content = f"Error reading note: {e}"
        
    return {
        "title": p["title"],
        "latest_content": content,
        "history": history
    }

def get_solution_data(prob_id, filename=None):
    tracker = load_json(TRACKER_FILE)
    problems = tracker.get("problems", [])
    p = None
    for item in problems:
        if item["id"].lower() == prob_id.lower() or item["title"].lower() == prob_id.lower():
            p = item
            break
    if not p:
        matches = [item for item in problems if prob_id.lower() in item["title"].lower()]
        if len(matches) == 1:
            p = matches[0]
    if not p:
        return None
        
    slug = get_problem_slug(p)
    prob_sols_dir = SOLUTIONS_DIR / slug
    
    sol_files = []
    if prob_sols_dir.exists():
        sol_files = list(prob_sols_dir.glob("*.py"))
        sol_files.sort(key=lambda x: x.name, reverse=True)
        
    if not sol_files:
        legacy_file = get_latest_file(SOLUTIONS_DIR, slug, ".py")
        if legacy_file:
            sol_files = [legacy_file]
            
    if not sol_files:
        return {
            "title": p["title"],
            "latest_content": "",
            "history": []
        }
        
    history = [f.name for f in sol_files]
    
    selected_file = None
    if filename:
        # Prevent path traversal
        try:
            safe_path = Path(prob_sols_dir / filename).resolve()
            if safe_path.exists() and (safe_path.parent.resolve() == prob_sols_dir.resolve() or (legacy_file and safe_path.resolve() == legacy_file.resolve())):
                selected_file = safe_path
        except Exception:
            pass
    if not selected_file:
        selected_file = sol_files[0]
        
    content = ""
    try:
        with open(selected_file, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        content = f"Error reading solution: {e}"
        
    return {
        "title": p["title"],
        "latest_content": content,
        "history": history
    }

class DSAServerHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
        
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()
        
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()
        
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        query = urllib.parse.parse_qs(parsed_path.query)
        
        if path in ["/", "/index.html"]:
            html_path = DSA_DIR / "web" / "index.html"
            if html_path.exists():
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                with open(html_path, "rb") as f:
                    self.wfile.write(f.read())
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"index.html not found")
            return
            
        if path.startswith("/api/"):
            self.handle_api_get(path, query)
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")
            
    def handle_api_get(self, path, query):
        if path == "/api/streak":
            tracker = load_json(TRACKER_FILE)
            curr, best, _ = compute_streak_values(tracker)
            res = { "current": curr, "best": best }
            self.send_json(res)
            
        elif path == "/api/dashboard":
            tracker = load_json(TRACKER_FILE)
            problems = tracker.get("problems", [])
            today = str(date.today())
            due_problems = [p for p in problems if p.get("status") == "done" and p.get("next_review") and p["next_review"] <= today]
            due_problems.sort(key=lambda x: x["next_review"])
            due_list = due_problems[:2]
            in_progress = [p for p in problems if p.get("status") == "in progress"]
            
            # Fetch up to 3 upcoming revisions (due in the future)
            upcoming_problems = [p for p in problems if p.get("status") == "done" and p.get("next_review") and p["next_review"] > today]
            upcoming_problems.sort(key=lambda x: x["next_review"])
            upcoming_list = upcoming_problems[:3]
            
            res = {
                "due": due_list,
                "in_progress": in_progress,
                "upcoming": upcoming_list,
                "today": today
            }
            self.send_json(res)
            
        elif path.startswith("/api/note/"):
            prob_id = path[len("/api/note/"):]
            filename = query.get("file", [None])[0]
            data = get_note_data(prob_id, filename)
            if data:
                self.send_json(data)
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"Problem not found")
                
        elif path.startswith("/api/solution/"):
            prob_id = path[len("/api/solution/"):]
            filename = query.get("file", [None])[0]
            data = get_solution_data(prob_id, filename)
            if data:
                self.send_json(data)
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"Problem not found")
                
        elif path == "/api/stats":
            tracker = load_json(TRACKER_FILE)
            problems = tracker.get("problems", [])
            solved = [p for p in problems if p.get("status") == "done" and p.get("last_solved")]
            date_counts = {}
            for p in solved:
                d = p["last_solved"]
                date_counts[d] = date_counts.get(d, 0) + 1
            res = {
                "total_solved": len(solved),
                "timeline": date_counts
            }
            self.send_json(res)
            
        elif path == "/api/theory":
            if THEORY_DIR.exists():
                guides = [f.stem for f in sorted(THEORY_DIR.glob("*.md"))]
                self.send_json(guides)
            else:
                self.send_json([])
                
        elif path.startswith("/api/theory/"):
            name = path[len("/api/theory/"):]
            theory_file = None
            for n in [name, name.lower().replace(" ", "_"), name.lower().replace("_", "-")]:
                p = THEORY_DIR / f"{n}.md"
                if p.exists():
                    theory_file = p
                    break
            if theory_file:
                self.send_response(200)
                self.send_header("Content-Type", "text/markdown; charset=utf-8")
                self.end_headers()
                with open(theory_file, "rb") as f:
                    self.wfile.write(f.read())
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"Theory guide not found")
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"API Endpoint not found")
            
    def do_POST(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith("/api/"):
            content_length = int(self.headers.get('Content-Length', 0))
            body_bytes = self.rfile.read(content_length) if content_length > 0 else b""
            body = {}
            if body_bytes:
                try:
                    body = json.loads(body_bytes.decode('utf-8'))
                except Exception:
                    self.send_response(400)
                    self.end_headers()
                    self.wfile.write(b"Invalid JSON")
                    return
            self.handle_api_post(path, body)
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")
            
    def handle_api_post(self, path, body):
        import contextlib
        import sys
        from io import StringIO
        
        @contextlib.contextmanager
        def capture_stdout():
            old_stdout = sys.stdout
            sys.stdout = StringIO()
            try:
                yield sys.stdout
            finally:
                sys.stdout = old_stdout
                
        prob_id = body.get("id")
        
        if path == "/api/start":
            if not prob_id:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Missing id")
                return
            with capture_stdout() as out:
                start_problem(prob_id)
            self.send_json({ "output": out.getvalue() })
            
        elif path == "/api/done":
            if not prob_id:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Missing id")
                return
            with capture_stdout() as out:
                complete_problem(prob_id, is_review=False)
            self.send_json({ "output": out.getvalue() })
            
        elif path == "/api/review":
            if not prob_id:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Missing id")
                return
            with capture_stdout() as out:
                complete_problem(prob_id, is_review=True)
            self.send_json({ "output": out.getvalue() })
            
        elif path == "/api/reset":
            if not prob_id:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Missing id")
                return
            with capture_stdout() as out:
                reset_problem(prob_id)
            self.send_json({ "output": out.getvalue() })
            
        elif path == "/api/search":
            query = body.get("query")
            pattern = body.get("pattern")
            difficulty = body.get("difficulty")
            results = search_problems(query, pattern, difficulty)
            self.send_json(results)
            
        elif path == "/api/save":
            file_type = body.get("type") # "note" or "solution"
            filename = body.get("filename")
            content = body.get("content", "")
            
            if not prob_id or not file_type or not filename:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Missing id, type, or filename")
                return
                
            tracker = load_json(TRACKER_FILE)
            problems = tracker.get("problems", [])
            p = None
            for item in problems:
                if item["id"].lower() == prob_id.lower() or item["title"].lower() == prob_id.lower():
                    p = item
                    break
            if not p:
                matches = [item for item in problems if prob_id.lower() in item["title"].lower()]
                if len(matches) == 1:
                    p = matches[0]
            if not p:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"Problem not found")
                return
                
            slug = get_problem_slug(p)
            target_dir = NOTES_DIR / slug if file_type == "note" else SOLUTIONS_DIR / slug
            
            try:
                safe_path = Path(target_dir / filename).resolve()
                if not safe_path.parent.resolve() == target_dir.resolve():
                    self.send_response(403)
                    self.end_headers()
                    self.wfile.write(b"Access Denied")
                    return
                    
                target_dir.mkdir(parents=True, exist_ok=True)
                with open(safe_path, "w", encoding="utf-8") as f:
                    f.write(content)
                self.send_json({ "success": True, "message": f"Saved {file_type} successfully." })
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(f"Error saving file: {e}".encode('utf-8'))
            
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"API Endpoint not found")
            
    def send_json(self, data):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

def start_web_server(port=8000):
    """Starts the local web server and opens the browser."""
    import webbrowser
    server_address = ('', port)
    try:
        httpd = HTTPServer(server_address, DSAServerHandler)
        url = f"http://localhost:{port}/"
        print(f"🚀 DSA Tracker Web App is running at: {url}")
        print("💡 Press Ctrl+C to stop the server.")
        
        try:
            webbrowser.open(url)
        except Exception:
            pass
            
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped.")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

def print_commands():
    """Prints the command usage list."""
    commands_path = DSA_DIR / "COMMANDS.md"
    if commands_path.exists():
        with open(commands_path, "r", encoding="utf-8") as f:
            print(f.read())
    else:
        print("""
🛠️ Smart DSA Tracker Command Reference:
  python3 dsa_init.py dash                     - View today's revision queue
  python3 dsa_init.py start [ID/Title]         - Begin a problem (creates note and solution template inside problem directory)
  python3 dsa_init.py done [ID/Title]          - Complete a problem and schedule next review
  python3 dsa_init.py review [ID/Title]        - Complete a revision pass
  python3 dsa_init.py note [ID/Title]          - Open and print TRAP note
  python3 dsa_init.py solution [ID/Title]      - Open and print saved solution code
  python3 dsa_init.py export [ID/Title]        - Copy-paste note for AI review
  python3 dsa_init.py list [r|s]               - List all, roadmap, or striver problems
  python3 dsa_init.py status                   - Overall progress statistics
  python3 dsa_init.py theory [pattern]         - List all pattern theory guides or read one
  python3 dsa_init.py search [query]           - Search by keyword, pattern, or tag
  python3 dsa_init.py stats                    - Solve statistics and timelines
  python3 dsa_init.py streak                   - Solved streak tracker
  python3 dsa_init.py reset [ID/Title]         - Reset progress for a problem
  python3 dsa_init.py web                      - Start the interactive web application
  python3 dsa_init.py commands                 - Print this cheat sheet
""")

def main():
    initialize_tracker()
    
    parser = argparse.ArgumentParser(description="Smart DSA Tracker CLI")
    subparsers = parser.add_subparsers(dest="cmd", help="Sub-command to run")
    
    # dash / dashboard
    subparsers.add_parser("dash", aliases=["dashboard"], help="Show daily dashboard (2+2 rule)")
    
    # web / server
    subparsers.add_parser("web", aliases=["server"], help="Start the interactive web application")
    
    # start
    p_start = subparsers.add_parser("start", help="Start a problem")
    p_start.add_argument("id", help="Problem ID or Title (e.g. r1, 'Reverse the array')")
    
    # done
    p_done = subparsers.add_parser("done", help="Mark a problem as solved")
    p_done.add_argument("id", help="Problem ID or Title (e.g. r1, 'Reverse the array')")
    
    # review
    p_rev = subparsers.add_parser("review", help="Complete a scheduled revision pass")
    p_rev.add_argument("id", help="Problem ID or Title (e.g. r1, 'Reverse the array')")
    
    # note
    p_note = subparsers.add_parser("note", help="Print and open a TRAP note")
    p_note.add_argument("id", help="Problem ID or Title (e.g. r1, 'Reverse the array')")
    
    # solution
    p_sol = subparsers.add_parser("solution", help="Print and open a saved solution code")
    p_sol.add_argument("id", help="Problem ID or Title (e.g. r1, 'Reverse the array')")
    
    # export
    p_exp = subparsers.add_parser("export", help="Print TRAP note for AI chat copy-pasting")
    p_exp.add_argument("id", help="Problem ID or Title (e.g. r1, 'Reverse the array')")
    
    # list
    p_list = subparsers.add_parser("list", help="List problems")
    p_list.add_argument("track", nargs="?", choices=["r", "s"], help="Optional track filter (r: Roadmap, s: Striver)")
    
    # status
    subparsers.add_parser("status", help="Show overall progress statistics")
    
    # theory
    p_theo = subparsers.add_parser("theory", help="Show pattern theory guides")
    p_theo.add_argument("pattern", nargs="?", help="Optional pattern name (e.g. arrays, sliding_window)")
    
    # search
    p_search = subparsers.add_parser("search", help="Search across problem titles and notes")
    p_search.add_argument("query", nargs="?", default=None, help="Keyword to search")
    p_search.add_argument("--pattern", help="Filter by pattern tag")
    p_search.add_argument("--tag", dest="difficulty", help="Filter by difficulty (Easy, Medium, Hard)")
    
    # stats
    subparsers.add_parser("stats", help="Display solved progress statistics")
    
    # streak
    subparsers.add_parser("streak", help="Show your daily-practice streak")
    
    # commands
    subparsers.add_parser("commands", help="Show command cheat sheet")
    
    # reset
    p_reset = subparsers.add_parser("reset", help="Reset progress of a problem")
    p_reset.add_argument("id", help="Problem ID or Title (e.g. r1, 'Reverse the array')")
    
    # add
    p_add = subparsers.add_parser("add", help="Add a custom problem")
    p_add.add_argument("title", nargs="+", help="Problem title")
    p_add.add_argument("--pattern", default="N/A", help="Pattern name")
    
    # Parse args
    args = parser.parse_args()
    
    if not args.cmd:
        parser.print_help()
        return
        
    if args.cmd in ["dash", "dashboard"]:
        dashboard()
    elif args.cmd == "start":
        start_problem(args.id)
    elif args.cmd == "done":
        complete_problem(args.id, is_review=False)
    elif args.cmd == "review":
        complete_problem(args.id, is_review=True)
    elif args.cmd == "note":
        note_problem(args.id)
    elif args.cmd == "solution":
        solution_problem(args.id)
    elif args.cmd == "export":
        export_problem(args.id)
    elif args.cmd == "list":
        list_problems(args.track)
    elif args.cmd == "status":
        status_stats()
    elif args.cmd == "theory":
        theory_guide(args.pattern)
    elif args.cmd == "search":
        results = search_problems(args.query, args.pattern, args.difficulty)
        print(f"\n🔍 Search Results (found {len(results)} matches):")
        print(f"{'ID':<6} | {'Title':<45} | {'Pattern':<20} | {'Difficulty':<10}")
        print("-" * 90)
        for p in results:
            title = p["title"]
            if len(title) > 42:
                title = title[:39] + "..."
            print(f"{p['id']:<6} | {title:<45} | {p.get('pattern', 'N/A'):<20} | {p.get('difficulty', 'N/A'):<10}")
    elif args.cmd == "stats":
        show_stats()
    elif args.cmd == "streak":
        calculate_streak()
    elif args.cmd == "commands":
        print_commands()
    elif args.cmd == "reset":
        reset_problem(args.id)
    elif args.cmd == "add":
        add_problem(" ".join(args.title), args.pattern)
    elif args.cmd in ["web", "server"]:
        start_web_server()

if __name__ == "__main__":
    main()
