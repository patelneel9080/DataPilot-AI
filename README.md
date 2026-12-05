# DataPilot AI

**From raw data to meaningful decisions.**

Made by **Neel Patel**.

**GitHub repository:** [patelneel9080/DataPilot-AI](https://github.com/patelneel9080/DataPilot-AI)

DataPilot AI is a functional, no-code Streamlit application for data quality analysis, exploration, machine learning experiments, insight generation, and professional reporting.

> DataPilot AI uses only the uploaded dataset. It does not use external APIs or permanently store uploaded data.

## Features

- CSV/XLSX uploads with Excel sheet selection
- Dataset profiling and quality scoring
- Missing value, duplicate, outlier, identifier, correlation, and class imbalance detection
- Safe copy-based cleaning and cleaned CSV download
- Interactive Plotly charts with large-dataset sampling
- Classification and regression model comparison
- Stratified splits where appropriate, preprocessing pipelines, cross-validation, and leakage warnings
- Rule-based insights and professional PDF reports
- Minimal black-and-white interface with White, Black, and System appearance options in the top-right settings menu

## Project structure

The application separates UI pages, core data/ML/report logic, reusable components, utilities, and tests. The Streamlit entrypoint is `streamlit_app.py`.

## Screenshots

Screenshots of Overview, Explore, ML Lab, and Reports can be added here as the product evolves.

## Local setup

Requires Python 3.11 or a compatible supported Python version.

```bash
cd "C:\Users\rajw1\Downloads\DataPilot AI"
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`). Upload datasets from the bottom of the left sidebar. Use the top-right three-dot Settings menu to choose White, Black, or follow your operating system's appearance with System.

## Tests

```bash
pytest -q
```

## Publish on GitHub

```bash
git init
git add .
git commit -m "Build DataPilot AI"
git branch -M main
git remote add origin https://github.com/patelneel9080/DataPilot-AI.git
git push -u origin main
```

For an existing checkout, commit the changes and push with `git push`. Do not commit `.venv`, uploaded datasets, or generated PDF/CSV files. The supplied `.gitignore` excludes common generated artifacts.

## Deploy to Streamlit Community Cloud

1. Push the project to GitHub.
2. Open Streamlit Community Cloud and create a new app.
3. Select the repository and set the main file to `streamlit_app.py`.
4. Install dependencies from `requirements.txt`.
5. Deploy.

## Limitations

- Random splits may be inappropriate for time-ordered observations.
- Correlation findings do not establish causation.
- Held-out test metrics estimate this dataset's held-out performance and do not guarantee future performance.
- Uploaded datasets are limited to 200 MB and 500,000 rows for resource safety.
- XLS files require compatible spreadsheet support provided by the listed `xlrd` package.
