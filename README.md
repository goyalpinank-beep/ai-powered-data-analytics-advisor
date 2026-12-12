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
A `render.yaml` Blueprint is included in the repository.

1. Sign in to Render and choose **New → Blueprint**.
2. Connect the GitHub repository `goyalpinank-beep/ai-powered-data-analytics-advisor`.
3. Render reads `render.yaml` and prepares the Streamlit web service.
4. Provide your `GEMINI_API_KEY` when Render asks for the secret environment variable. Get a key from Google AI Studio. Never commit the key to GitHub or share it in public.
5. Apply the Blueprint and wait for Render's first deployment to finish. Render will provide the public `.onrender.com` URL.

## Privacy and limitations
The application sends the dataset profile and the first eight rows to Gemini when the user requests recommendations. Do not upload confidential or sensitive data without authorization. The app provides recommendations only; it does not train, tune or evaluate machine-learning models. Validate AI suggestions before business use.
