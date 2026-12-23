# Property Data Studio — GUI Prototype

A standalone PySide6 prototype for the redesigned Zillow property-search workspace.

## Run
Use the existing project virtual environment:
```powershell
python -m pip install -r requirements.txt
python main.py
```
Or run `launch.bat` to create a local `.venv`.

## Included
- VS Code-inspired dark workspace with activity bar, Explorer, tabs, output panel and status bar.
- Search opens Sale Search Configuration.
- No Start Scraping button in the top toolbar.
- Scrollable Sale filter configuration with a fixed Save footer.
- G8 F01–F13 controls based on the published evidence READMEs, preserving documented hierarchy and defaults.

## Deliberate boundaries
This is a GUI prototype. It does not connect to Zillow, generate production search URLs, run scraping, persist profiles, or modify the existing application. G6 controls beyond the documented scope available in the public docs are not guessed; the G6 section is marked for verified integration. F13's detailed control schema was not available in the fetched README, so it is shown as a clearly labelled placeholder pending its authoritative mapping.

The prototype is not an endorsement of bypassing website access controls. Respect site terms, rate limits and access restrictions.
