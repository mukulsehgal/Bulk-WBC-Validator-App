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

    # Validate columns
    missing_cols = [col for col in features_wbc if col not in df_val.columns]
    if missing_cols:
        st.error(f"Missing columns in uploaded file: {missing_cols}")
    else:
        # Ensure numeric and drop rows with missing values
        X_wbc = df_val[features_wbc].apply(pd.to_numeric, errors='coerce')
        X_wbc = X_wbc.dropna()
        df_val = df_val.loc[X_wbc.index]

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
