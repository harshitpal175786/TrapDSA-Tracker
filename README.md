# 🧠 TrapDSA-Tracker

A professional, zero-dependency daily practice companion and spaced repetition dashboard for mastering Data Structures and Algorithms (DSA). 

Designed to enforce active recall using the **TRAP method** (Test, Associate, Perform, Retain) and a structured **spaced repetition schedule**, this tracker supports both a rapid terminal CLI and a premium dark-mode glassmorphic Web App interface.

---

## 🚀 Key Features

* **Daily Morning Dashboard (2+2 Target):** Enforces a strict target of **2 New Questions** (of your choice) and up to **2 Revision Questions** (the most overdue ones selected by the scheduler) per day.
* **Interactive Web Dashboard:** A sleek, modern Single-Page Application (SPA) featuring glassmorphism layouts, terminal logs, and interactive stats charts.
* **Spaced Repetition Scheduler:** Automatically schedules review intervals following a linear progression: **1 day ➔ 3 days ➔ 7 days ➔ 21 days**.
* **TRAP active recall templates:** Automatically generates structured markdown templates (`dsa/notes/`) to draft approach logic and identify edge cases before coding.
* **Solution Code Versioning:** Creates solution templates (`dsa/solutions/`) and tracks your coding history over time.
* **AI Chat Note Exporter:** Instantly format your TRAP logic notes in clean markdown blocks ready to copy-paste to LLMs (Gemini, Claude, ChatGPT) for code review.
* **Pattern-Specific Theory Guides:** Access built-in theory summaries and templates for common patterns (Sliding Window, Two Pointers, etc.).
* **Daily Solved Streaks & Timeline Analytics:** Track practice streaks and view solve frequency trends using dynamic SVG line charts.

---

## 📂 Project Structure

All tracking data, notes, solutions, and guides are organized under the `dsa/` directory:

```text
TrapDSA-Tracker/
├── dsa_init.py          # CLI Router & HTTP API Server
├── dsa/
│   ├── tracker.json     # Spaced Repetition Database
│   ├── COMMANDS.md      # Command Reference Documentation
│   ├── web/
│   │   └── index.html   # Web Dashboard SPA
│   ├── notes/           # TRAP Notes (grouped by Problem ID)
│   ├── solutions/       # Solution Code attempts (grouped by Problem ID)
│   └── theory/          # Built-in Pattern Theory Guides
└── README.md
```

---

## 🛠️ Getting Started

### Prerequisites
TrapDSA-Tracker runs out-of-the-box on **Python 3.8+** using standard built-in libraries. **No pip installations or external dependencies are required.**

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/harshitpal175786/TrapDSA-Tracker.git
   cd TrapDSA-Tracker
   ```
2. Initialize the database (automatically loaded from roadmap data):
   ```bash
   python3 dsa_init.py dash
   ```

---

## 💻 Running the App

### 1. Launch the Interactive Web Dashboard
To start the API server and automatically open the graphical web dashboard in your browser, run:
```bash
python3 dsa_init.py web
```
*(Or use the alias: `python3 dsa_init.py server`)*

The dashboard will open at **`http://localhost:8000/`**. Here, you can:
* Input and start new problems.
* Edit TRAP notes and solution code directly in the browser.
* Mark problems as done or reviewed.
* Inspect progress stats and streak analytics.

### 2. Standard CLI Command Reference
If you prefer operating from the terminal, the CLI supports the following commands:

| Command | Usage | Description |
| :--- | :--- | :--- |
| `dash` / `dashboard` | `python3 dsa_init.py dash` | Display today's due revisions and in-progress tasks |
| `start` | `python3 dsa_init.py start "<Title/ID>"` | Begin a problem (creates TRAP notes & solutions templates) |
| `done` | `python3 dsa_init.py done "<Title/ID>"` | Mark problem solved (schedules next review) |
| `review` | `python3 dsa_init.py review "<Title/ID>"` | Complete a revision pass (updates spaced step interval) |
| `note` | `python3 dsa_init.py note "<Title/ID>"` | Print notes and open the file in your default editor |
| `solution` | `python3 dsa_init.py solution "<Title/ID>"` | Print solution code and open it in your code editor |
| `export` | `python3 dsa_init.py export "<Title/ID>"` | Print TRAP note in format ready for AI review |
| `search` | `python3 dsa_init.py search "<query>"` | Search query keyword across titles and note contents |
| `streak` | `python3 dsa_init.py streak` | Display current and best consecutive daily streaks |
| `theory` | `python3 dsa_init.py theory [pattern]` | View theory guide summaries or list available patterns |
| `stats` | `python3 dsa_init.py stats` | View historical solved timeline charts |
| `reset` | `python3 dsa_init.py reset "<Title/ID>"` | Reset tracking metrics and scheduling history for a problem |
| `commands` | `python3 dsa_init.py commands` | Print the CLI cheat sheet reference |

---

## 🧠 Spaced Repetition Workflow

1. **Morning Review (`dash`):** Review your Revision Queue. Open past code (`solution`) to recall the logic.
2. **Revise & Log (`review`):** Code the due revisions. Once completed, run `review` to schedule them ahead.
3. **Solve 2 New (`start`):** Pick 2 new questions. Run `start` to create files.
4. **Logic Draft (TRAP):** Fill in the active recall templates in your markdown notes, review edge cases, and run `export` to verify your approach with an AI review.
5. **Code & Mark (`done`):** Code your solutions. Once accepted, mark them `done` to queue them for revision tomorrow.
