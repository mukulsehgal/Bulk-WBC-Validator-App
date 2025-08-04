import streamlit as st
import pandas as pd
import joblib
import numpy as np
import io

# Load the trained WBC prediction model (with pH as input feature)
wbc_model = joblib.load("DKA_WBC_Predictor_With_pH.pkl")

st.title("Bulk WBC Prediction Tool")
st.write("Upload an Excel file with pH and lab values to get WBC predictions in bulk.")

# File uploader
uploaded_file = st.file_uploader("Upload Excel file", type=["xlsx"])

if uploaded_file is not None:
    df_val = pd.read_excel(uploaded_file)
    st.write("Uploaded Data Preview:")
    st.dataframe(df_val.head())

    # Features required for prediction
    features_wbc = ['PH', 'HGB_ALC_RESULT', 'PO2', 'PCO2', 'BASE_EXCESS', 'FIO2_VENOUS', 'O2_SAT_CALC_VENOUS',
                    'SODIUM', 'POTASSIUM', 'CHLORIDE', 'GLUCOSE', 'BUN', 'CREATININE', 'ANION_GAP', 'HC03',
                    'RED_BLOOD_CELL', 'HEMATOCRIT', 'MEAN_CELL_VOL', 'MEAN_CELL_HEMOGLOBIN',
                    'MEAN_CELL_HEMOGLOBIN_CONCENT', 'RDW_SD', 'MEAN_PLATELET_VOL', 'PLATELET', 'HEMOGLOBIN']

    # Fallback/default values for missing inputs
    fallback_values = {
        'HGB_ALC_RESULT': 8.0,
        'PO2': 60.0,
        'PCO2': 30.0,
        'BASE_EXCESS': -10.0,
        'FIO2_VENOUS': 21.0,
        'O2_SAT_CALC_VENOUS': 75.0,
        'SODIUM': 135.0,
        'POTASSIUM': 4.5,
        'CHLORIDE': 105.0,
        'GLUCOSE': 300.0,
        'BUN': 15.0,
        'CREATININE': 1.0,
        'ANION_GAP': 18.0,
        'HC03': 15.0,
        'RED_BLOOD_CELL': 5.0,
        'HEMATOCRIT': 40.0,
        'MEAN_CELL_VOL': 85.0,
        'MEAN_CELL_HEMOGLOBIN': 28.0,
        'MEAN_CELL_HEMOGLOBIN_CONCENT': 33.5,
        'RDW_SD': 42.0,
        'MEAN_PLATELET_VOL': 10.0,
        'PLATELET': 300.0,
        'HEMOGLOBIN': 13.5
    }

    # Ensure numeric and fill missing values with defaults
    X_wbc = df_val[features_wbc].apply(pd.to_numeric, errors='coerce').fillna(value=fallback_values)

    # Predict WBC
    df_val['Predicted_WBC'] = wbc_model.predict(X_wbc)

    st.success("Prediction Complete!")
    st.write(df_val[['PH', 'Predicted_WBC']])

    # Function to convert DataFrame to Excel in-memory
    def convert_df_to_excel(df):
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False)
        processed_data = output.getvalue()
        return processed_data

    # Download button
    st.download_button(
        label="Download Predictions as Excel",
        data=convert_df_to_excel(df_val),
        file_name='WBC_Predictions.xlsx',
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
