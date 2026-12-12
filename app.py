import os, json, requests
import pandas as pd
import streamlit as st

st.set_page_config(page_title="AI-Powered Data Analytics Advisor", page_icon="📊", layout="wide")
st.title("📊 AI-Powered Data Analytics Advisor")
st.caption("Upload a CSV or Excel dataset for automatic profiling, data-quality checks, and Gemini-powered analytical recommendations.")

def load_data(file):
    name = file.name.lower()
    if name.endswith(".csv"):
        try:
            return pd.read_csv(file)
        except UnicodeDecodeError:
            file.seek(0)
            return pd.read_csv(file, encoding="latin-1")
    return pd.read_excel(file)

def build_profile(df):
    profile = {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_cells": int(df.isna().sum().sum()),
        "column_details": []
    }
    for column in df.columns:
        series = df[column]
        info = {
            "name": str(column),
            "dtype": str(series.dtype),
            "non_null": int(series.notna().sum()),
            "missing": int(series.isna().sum()),
            "missing_percent": round(float(series.isna().mean() * 100), 2),
            "unique": int(series.nunique(dropna=True))
        }
        if pd.api.types.is_numeric_dtype(series):
            info["numeric_summary"] = {
                key: (None if pd.isna(value) else float(value))
                for key, value in series.describe().to_dict().items()
            }
            info["zero_count"] = int((series == 0).sum())
            info["negative_count"] = int((series < 0).sum())
        else:
            info["top_values"] = {
                str(key): int(value)
                for key, value in series.astype("string").value_counts().head(5).items()
            }
        profile["column_details"].append(info)
    profile["constant_columns"] = [
        str(column) for column in df.columns
        if df[column].nunique(dropna=False) <= 1
    ]
    return profile

def get_gemini_recommendations(api_key, model, profile, df, objective):
    sample = df.head(8).astype(object).where(pd.notna(df.head(8)), None).to_dict(orient="records")
    prompt = f"""
You are a careful business data-science advisor. Analyze the dataset profile and sample.
User's analytical objective: {objective or "Infer sensible objectives from the dataset."}
PROFILE: {json.dumps(profile, ensure_ascii=False, default=str)}
FIRST EIGHT ROWS: {json.dumps(sample, ensure_ascii=False, default=str)}

Infer only objectives supported by the available columns. Dynamically choose suitable methods; do not use a fixed algorithm menu or invent a target variable. Recommend and rank algorithms, explain their fit, identify required input/target columns, alternatives, preprocessing, evaluation metrics, business uses, expected outcomes and limitations. Include data quality actions and statistical techniques. Distinguish classification, regression, clustering, association, forecasting, dimensionality reduction and statistical analysis where relevant. Do not claim models have been trained. If no defensible target exists, recommend exploratory analysis or clustering.

Return only valid JSON with these keys:
dataset_understanding,
analytical_objectives (array of objects containing objective, business_question, problem_type, recommended_algorithm, alternatives, required_columns, selection_justification, preprocessing, evaluation_metrics, business_application, expected_outcome, limitations),
data_quality_and_preprocessing,
statistical_techniques,
overall_recommendation,
cautions.
"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    response = requests.post(
        url,
        params={"key": api_key},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"}
        },
        timeout=90
    )
    response.raise_for_status()
    text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(text)

with st.sidebar:
    st.header("Gemini API settings")
    api_key = st.text_input("Gemini API key", type="password", value=os.getenv("GEMINI_API_KEY", ""))
    model = st.text_input("Gemini model", value="gemini-3.8-flash")
    st.caption("Create a key in Google AI Studio. Keep it private; do not commit it to GitHub.")

uploaded = st.file_uploader("Upload your dataset", type=["csv", "xlsx", "xls"])
objective = st.text_input("Optional analytical objective", placeholder="e.g. understand sales drivers or customer segments")

if uploaded:
    try:
        df = load_data(uploaded)
        if df.empty:
            st.error("The uploaded dataset contains no rows.")
            st.stop()
        profile = build_profile(df)
        a, b, c, d = st.columns(4)
        a.metric("Rows", f"{len(df):,}")
        b.metric("Columns", f"{len(df.columns):,}")
        c.metric("Missing cells", f"{profile['missing_cells']:,}")
        d.metric("Duplicate rows", f"{profile['duplicate_rows']:,}")

        st.subheader("Dataset preview")
        st.dataframe(df.head(20), use_container_width=True)

        st.subheader("Automatic column profiling")
        summary = [{
            "Column": col["name"], "Detected type": col["dtype"],
            "Non-null": col["non_null"], "Missing": col["missing"],
            "Missing %": col["missing_percent"], "Unique": col["unique"]
        } for col in profile["column_details"]]
        st.dataframe(pd.DataFrame(summary), use_container_width=True)

        with st.expander("Data quality checks", expanded=True):
            st.write(f"Missing cells: {profile['missing_cells']}")
            st.write(f"Duplicate rows: {profile['duplicate_rows']}")
            st.write("Constant columns:", profile["constant_columns"] or "None detected")
            for col in profile["column_details"]:
                if col["missing_percent"] >= 40:
                    st.warning(f"High missingness in '{col['name']}': {col['missing_percent']}%")

        with st.expander("Detailed profile (JSON)"):
            st.json(profile)

        if st.button("Generate dataset-specific AI recommendations", type="primary"):
            if not api_key:
                st.error("Enter your Gemini API key in the sidebar to enable AI recommendations.")
            else:
                with st.spinner("Gemini is analyzing the dataset profile and sample..."):
                    try:
                        st.session_state["advisor_result"] = get_gemini_recommendations(
                            api_key, model.strip(), profile, df, objective
                        )
                        st.session_state["advisor_filename"] = uploaded.name
                    except Exception as error:
                        st.error(f"AI analysis failed: {error}")

        result = st.session_state.get("advisor_result")
        if result and st.session_state.get("advisor_filename") == uploaded.name:
            st.subheader("Gemini AI recommendations")
            st.write(result.get("dataset_understanding", ""))
            for index, item in enumerate(result.get("analytical_objectives", []), start=1):
                heading = item.get("objective", "Analytical objective")
                algorithm = item.get("recommended_algorithm", "")
                with st.expander(f"{index}. {heading} — {algorithm}", expanded=True):
                    for key in [
                        "business_question", "problem_type", "recommended_algorithm",
                        "selection_justification", "required_columns", "alternatives",
                        "preprocessing", "evaluation_metrics", "business_application",
                        "expected_outcome", "limitations"
                    ]:
                        st.markdown(f"**{key.replace('_', ' ').title()}**")
                        st.write(item.get(key, ""))

            for key in [
                "data_quality_and_preprocessing", "statistical_techniques",
                "overall_recommendation", "cautions"
            ]:
                st.subheader(key.replace("_", " ").title())
                st.write(result.get(key, ""))

            report = {"dataset_profile": profile, "gemini_recommendations": result}
            st.download_button(
                "Download analysis report (JSON)",
                json.dumps(report, indent=2, ensure_ascii=False, default=str),
                file_name="data_analytics_advisor_report.json",
                mime="application/json"
            )
    except Exception as error:
        st.error(f"Could not read the uploaded dataset: {error}")
else:
    st.info("Upload a CSV or Excel file to begin.")
    st.markdown("""
    **Application features**
    - CSV and Excel dataset upload
    - Automatic dataset and column profiling
    - Missing-value, duplicate-row and constant-column checks
    - Gemini-generated analytical objectives and dynamically selected algorithms
    - Preprocessing, evaluation metrics, statistical techniques and business applications
    - Downloadable JSON analysis report
    """)
