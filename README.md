# Common Ground

**Find your people. Build something that matters.**

Common Ground is a student-focused platform concept that brings together:
- **HackMate** — browse potential hackathon teammates by skill and experience.
- **MentorMatch** — discover mentors and book mentoring sessions.
- **CivicTrack** — report campus/community issues and track their status.
- **Risk Radar** — estimate academic risk using student performance indicators.
- **Deadline Tracker** — organise tasks and identify deadline collisions.

## Files

| File | Purpose |
|---|---|
| `index.html` | Main Common Ground web interface (HTML, CSS and JavaScript are included in this file). |
| `deadline_detector.py` | Command-line deadline collision detector. Uses SQLite to save tasks in `deadlines.db`. |
| `risk_predictor.py` | Machine-learning academic risk prediction demo. Trains and compares classification models. |
| `requirements.txt` | Python packages needed for the risk predictor. |

## View the website

The website is a static front-end page. It loads React, HTM and Tailwind CSS from public CDNs, so an internet connection is needed for those libraries.

### Run locally
1. Download or clone this repository.
2. Open `index.html` in a web browser.

### Publish with GitHub Pages
1. Open this repository on GitHub.
2. Go to **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**.
4. Select branch **main** and folder **/(root)**, then save.
5. Wait for GitHub Pages to publish the site. The published URL will appear in the Pages section.

## Run the Python programs

Python 3 is required.

### Deadline Tracker
No third-party package is required.

```bash
python deadline_detector.py add "Physics lab record" Physics "Lab record" 2026-12-04 3 Medium
python deadline_detector.py list
python deadline_detector.py check --window 2
python deadline_detector.py done 1
```

Other commands include `delete ID` and `list --search KEYWORD`. The database file `deadlines.db` is created automatically in the working directory.

### Risk Radar
Install dependencies:

```bash
pip install -r requirements.txt
```

Run with generated demonstration data:

```bash
python risk_predictor.py
```

Predict for a sample student (features are ordered as attendance, GPA, assignments, quiz, study hours, mentoring, internet):

```bash
python risk_predictor.py --student 72 6.8 65 48 6 0 1
```

You can also provide a CSV file containing the seven feature columns and a `risk` column (`Low`, `Medium` or `High`):

```bash
python risk_predictor.py --csv students.csv
```

The default data is synthetic demonstration data, not actual student records. Predictions are educational demonstrations and should not be treated as definitive academic assessments.

## Notes

- The website's interactive data is currently stored in the browser/session as implemented in the supplied HTML; it is not connected to the Python scripts or a shared online database.
- GitHub Pages hosts the static website only. It does **not** execute the Python programs. Run the Python files locally or deploy a Python backend separately if you later connect them to the website.
- The sample mentor, teammate and civic issue entries are demonstration content.
