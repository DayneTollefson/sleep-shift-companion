# Sleep & Shift Companion — Streamlit prototype

An interactive sleep diary and educational tool for **healthcare shift workers**, designed for an industrial–organizational psychology class project. Visually inspired by modern wellness dashboards (dark navy, lavender, quiet visualizations), but not affiliated with or copied from Oura.

## Run it locally

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Install packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start the app:

   ```bash
   python -m streamlit run app.py
   ```

5. The browser opens at `http://localhost:8501` (or the address Streamlit prints).

## What it does

- Logs sleep start/end, hours slept, shift type, restfulness, fatigue, caffeine timing, sleeping conditions, missed breaks, and optional notes.
- Supports overnight sleep **and daytime sleep after night shifts** by tracking start and end dates separately.
- Displays recent sleep, fatigue and restfulness charts.
- Gives transparent, rule-based educational suggestions based on the user's own entries, with links to research and practical sleep tips.
- Stores records in a local SQLite file (`sleep_shift_companion.sqlite3`), and allows CSV export, selective deletion, and complete deletion.
- Includes a button to add **fictional demo data** for class presentations.

## Important limitations and privacy

- **Classroom prototype only.** No accounts, encryption, or multi-user separation. Do not deploy it publicly or collect real staff data without privacy/security design and organizational approval.
- Do not enter patient names, patient details, or private workplace information.
- Data is stored on whichever computer/server runs the Streamlit app, **not automatically on each employee's device**. Keep the server local for the classroom demo.
- Self-reported time in bed may not equal actual sleep time; the app does **not** measure sleep stages or validate sleep quality.
- No medical diagnosis, individualized treatment, clinical prediction, "readiness score," or fitness-for-duty evaluation. Follow your hospital's safety rules if fatigue affects work.
- Suggestions are educational, from transparent rules, and the project has **not** been evaluated for improving patient safety or performance.

## Evidence behind the content

1. [Mayo Clinic sleep tips](https://www.mayoclinic.org/healthy-lifestyle/adult-health/in-depth/sleep/art-20048379) — schedules, caffeine timing, sleep environment, relaxing routines, and seeking care when sleep problems persist.
2. [National Sleep Foundation sleep tips](https://www.thensf.org/sleep-tips/) — dark, cool, quiet sleeping spaces, consistent routines, and limiting caffeine near bedtime.
3. [Caruso (2014), *Negative Impacts of Shiftwork and Long Work Hours*](https://pmc.ncbi.nlm.nih.gov/articles/PMC4629843/) — shift scheduling, sleep opportunity, employer role in fatigue management.
4. [Chukwunonso-Ogbu et al. (2025), healthcare fatigue audit](https://pmc.ncbi.nlm.nih.gov/articles/PMC12619980/) — fatigue and workplace safety concerns. Its findings are from one sample, not national estimates.

The [CDC Stacks page](https://stacks.cdc.gov/view/cdc/36380) is the same Caruso article. The supplied Harvard School of Medicine page was not accessible at build time, so the app does not attribute recommendations to it.

## Ideas for a future version

- Secure logins and separate records for each user.
- Optional sleep schedule planning around actual shift assignments.
- Data export to a hospital-approved secure system (only after privacy review).
- An opt-in weekly reflection summary; no manager access to identifiable sleep logs by default.
- Accessibility testing and usability feedback from healthcare workers.
