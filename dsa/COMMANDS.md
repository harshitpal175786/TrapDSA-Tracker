# 🛠️ Smart DSA Tracker: Complete Command Reference

This guide provides usage information, concrete examples, and a day-to-day walkthrough of your practice using the **TRAP** method and **Spaced Repetition**.

---

## 📋 Command Reference

### 1. View Daily Dashboard
See what is due for revision today and check what is currently in progress.
* **Command:**
  ```bash
  python3 dsa_init.py dash
  ```
* **Example Output:**
  ```
  ==================================================
  🧠   DSA DASHBOARD — Daily Review Tracker   🧠
  ==================================================
  
  📅 REVISION QUEUE (Target: 2)
    - [u1] Two Sum - Pattern: Custom (due today)
  
  ⏳ CURRENTLY IN PROGRESS
    - [r2] Find the maximum and minimum element in an array
  
  💡 HOW TO START A NEW QUESTION:
    python3 dsa_init.py start "Question Title"
    *Example:* python3 dsa_init.py start "Two Sum"
  ==================================================
  ```

### 2. Start a Problem
Begin a problem by its ID or Title. It sets status to `in progress`, auto-creates a problem subfolder with today's date-named `.md` (note) and `.py` (solution) files, and suggests a theory guide.
* **Command:**
  ```bash
  python3 dsa_init.py start "Problem Title or ID"
  ```
* **Examples:**
  * Start by Roadmap ID: `python3 dsa_init.py start r2`
  * Start by custom title on the fly: `python3 dsa_init.py start "Valid Parentheses"`

### 3. Mark a Problem as Solved
When you finish coding, mark the problem as complete. This schedules the next revision pass.
* **Command:**
  ```bash
  python3 dsa_init.py done "Problem Title or ID"
  ```
* **Example:**
  `python3 dsa_init.py done "Valid Parentheses"`
  *(Schedules review for 1 day later)*

### 4. Complete a Revision Pass
When you complete a scheduled revision, run the review command to schedule the next pass.
* **Command:**
  ```bash
  python3 dsa_init.py review "Problem Title or ID"
  ```
* **Example:**
  `python3 dsa_init.py review "Valid Parentheses"`
  *(Schedules next review for 3 days later, moving from 1 ➔ 3 ➔ 7 ➔ 21 days)*

### 5. Open & View TRAP Note
Print the TRAP note for a problem, list all past attempts with dates, and open the latest note in your markdown editor.
* **Command:**
  ```bash
  python3 dsa_init.py note "Problem Title or ID"
  ```
* **Example:**
  `python3 dsa_init.py note "Two Sum"`

### 6. View Saved Solution Code
Print your coding history for a problem, display the latest solution code in the terminal, and open the `.py` file in your default code editor.
* **Command:**
  ```bash
  python3 dsa_init.py solution "Problem Title or ID"
  ```
* **Example:**
  `python3 dsa_init.py solution "Two Sum"`

### 7. Export TRAP Note for AI Review
Print the TRAP note in a clean format ready for copy-pasting to an AI chat (Gemini/ChatGPT/Claude).
* **Command:**
  ```bash
  python3 dsa_init.py export "Problem Title or ID"
  ```
* **Example:**
  `python3 dsa_init.py export "Two Sum"`

### 8. List Problems
List all problems in the database or filter by track.
* **Command:**
  ```bash
  python3 dsa_init.py list [r|s]
  ```
* **Examples:**
  * List Roadmap: `python3 dsa_init.py list r`
  * List Striver: `python3 dsa_init.py list s`
  * List All: `python3 dsa_init.py list`

### 9. View Progress Statistics
Show overall progress breakdown by track, status, and difficulty.
* **Command:**
  ```bash
  python3 dsa_init.py status
  ```

### 10. Read Theory Guides
List available guides or display a specific guide.
* **Command:**
  ```bash
  python3 dsa_init.py theory [pattern-name]
  ```
* **Examples:**
  * List Guides: `python3 dsa_init.py theory`
  * Read Guide: `python3 dsa_init.py theory sliding_window`

### 11. Search Across Titles and Notes
Search for a keyword in titles and note text, or filter by pattern and difficulty.
* **Command:**
  ```bash
  python3 dsa_init.py search "keyword" [--pattern "pattern"] [--tag "difficulty"]
  ```
* **Example:**
  `python3 dsa_init.py search "reverse" --tag Easy`

### 12. View Analytics Stats
Visualize solved timelines.
* **Command:**
  ```bash
  python3 dsa_init.py stats
  ```

### 13. Check Solved Streak
See your current and best daily solved streaks.
* **Command:**
  ```bash
  python3 dsa_init.py streak
  ```

### 14. Reset Progress
Reset a problem's status, history, and review dates.
* **Command:**
  ```bash
  python3 dsa_init.py reset "Problem Title or ID"
  ```
* **Example:**
  `python3 dsa_init.py reset "Two Sum"`

### 15. Start Interactive Web Application
Launch the graphical browser dashboard to manage all your problems, revisions, and streaks.
* **Command:**
  ```bash
  python3 dsa_init.py web
  ```
  *(Or use the alias: `python3 dsa_init.py server`)*

---

## 🔄 Walkthrough: A Typical Daily Session

Here is exactly how you practice day-to-day using the **2 New + 2 Revisions** framework:

### Step 1: Open Your Dashboard
First thing in the morning, check your dashboard to see what is due:
```bash
python3 dsa_init.py dash
```
*Suppose the dashboard lists 2 due revisions: `u1` ("Two Sum") and `r1` ("Reverse the array").*

### Step 2: Complete Your Revisions
For each due revision:
1. Open the solution history to see how you solved it last time:
   ```bash
   python3 dsa_init.py solution "Two Sum"
   ```
2. Re-explain the logic to yourself (active recall), check edge cases, and run the code.
3. Once completed, run the `review` command:
   ```bash
   python3 dsa_init.py review "Two Sum"
   python3 dsa_init.py review "Reverse the array"
   ```
   *(This shifts their next reviews to 3 or 7 days out, clearing them from today's list).*

### Step 3: Solve Your 2 New Questions
Now, select 2 new questions you want to solve today (for example, "3Sum" and "Valid Parentheses"):

1. **Start the first question:**
   ```bash
   python3 dsa_init.py start "3Sum"
   ```
   *Creates `dsa/notes/u2_3sum/2026-06-16.md` and `dsa/solutions/u2_3sum/2026-06-16.py`.*
2. **Fill in the TRAP Note:** Open the generated `.md` file, explain your English logic in `Test`, specify the pattern in `Associate`, and answer the edge-case checks in `Perform`.
3. **AI Logic Review:** Copy the note to paste to Claude/Gemini:
   ```bash
   python3 dsa_init.py export "3Sum"
   ```
   *Ask the AI: "Review my logic for 3Sum before I start coding."*
4. **Code the Solution:** Once the logic is approved, open `dsa/solutions/u2_3sum/2026-06-16.py` and write your code.
5. **Mark Done:** Once you successfully submit/test the code:
   ```bash
   python3 dsa_init.py done "3Sum"
   ```
   *(Schedules it for revision tomorrow).*

Repeat this process for your second new question (e.g. `start "Valid Parentheses"`).

### Step 4: Check Streak
Check your daily solved streak to keep yourself motivated:
```bash
python3 dsa_init.py streak
```
*You are all set for the day!*

---

## 🌐 Walkthrough: The Interactive Web Dashboard

Alternatively, you can perform all your daily operations in a polished visual UI.

### Step 1: Start the Server
Launch the interactive web application:
```bash
python3 dsa_init.py web
```
This starts the local HTTP API server on port 8000 and automatically opens `http://localhost:8000/` in your browser.

### Step 2: Interact with the UI
* **Dashboard Tab**:
  * View your active **Revision Queue** (overdue tasks listed first) and **In Progress** items.
  * Start any question by typing in the custom input box at the top and pressing enter.
  * Click **Note** or **Code** on any item to open the code preview modal.
  * Once done with a revision or solve, click **Reviewed** or **Done** to automatically schedule its next review date and log history. All standard console output is captured and displayed in a sleek overlay terminal!
  * Check the **Upcoming Revision Schedule Reminders** list to see exactly what revisions are coming up over the next few days.
* **Problems Database Tab**:
  * View your entire DSA roadmap and search/filter by keyword, track, or current status.
* **Analytics & Streak Tab**:
  * Track your current and best daily solved streaks.
  * View your historical solve frequency chart rendered dynamically using a clean SVG line chart.
* **Theory Hub Tab**:
  * Read pattern guide definitions (e.g. `arrays`, `sliding_window`) rendered directly from the markdown guides.
* **History Version Browser**:
  * When viewing a TRAP Note or Solution Code in the modal, click different dates in the sidebar to review your progression of notes and code attempts side-by-side.
* **Inline Notes & Code Editor**:
  * Toggle **Edit** mode inside the modal to write solution code or fill in your TRAP notes directly from the web interface. Click **Save** to write the content back to your local files instantly.
