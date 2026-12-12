# AI-Powered Data Analytics Advisor

A Streamlit application for the Entrepreneurship and Innovation Marks Improvement Exercise II.

## Features
- Upload CSV, XLSX and XLS datasets.
- Profile dataset dimensions, inferred column types, missing values, unique values, numeric summaries and common categorical values.
- Screen for duplicate rows, missingness and constant columns.
- Use Google Gemini to infer analytical objectives and recommend suitable algorithms dynamically.
- Explain algorithm selection, alternatives, required columns, preprocessing, evaluation metrics, business applications, outcomes and limitations.
- Download recommendations as JSON.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
Enter a Gemini API key in the sidebar. Create one at https://aistudio.google.com/app/apikey.

## Deploy on Render
Create a new Web Service, connect this repository, choose Python, use build command `pip install -r requirements.txt`, and start command:
```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```
Set `GEMINI_API_KEY` as a secret environment variable in Render (never commit the key to GitHub). The app also supports entering the key in the sidebar.

## Privacy and limitations
The application sends the dataset profile and the first eight rows to Gemini when the user requests recommendations. Do not upload confidential or sensitive data without authorization. The app provides recommendations only; it does not train, tune or evaluate machine-learning models. Validate AI suggestions before business use.
