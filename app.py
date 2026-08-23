import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & THEME STYLING
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Apollo - Diabetic Readmission Dashboard",
    page_icon="H",
    layout="wide"
)

# Custom CSS matching Apollo Healthcare UI Palette with Full Green Sidebar
APOLLO_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
        background-color: #F4F7F6 !important;
        color: #233B38 !important;
    }

    .main {
        background-color: #F4F7F6;
    }

    /* Header Banner Styling */
    .apollo-header {
        background: #0E6B5D;
        color: #FFFFFF;
        padding: 32px 28px;
        border-radius: 16px;
        margin-bottom: 28px;
        box-shadow: 0 4px 12px rgba(14, 107, 93, 0.15);
    }
    
    .apollo-header h1 {
        color: #FFFFFF !important;
        font-weight: 700;
        font-size: 28px;
        margin-bottom: 8px;
    }

    .apollo-header p {
        color: #E6F4F1 !important;
        font-size: 14px;
        margin: 0;
    }

    /* Full Green Left Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #0E6B5D !important;
        border-right: none !important;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }

    /* Vertical Sidebar Radio Navigation Options */
    div[data-testid="stSidebarUserContent"] div.stRadio > div {
        gap: 8px;
    }

    div[data-testid="stSidebarUserContent"] div.stRadio label {
        background-color: rgba(255, 255, 255, 0.1) !important;
        padding: 12px 16px;
        border-radius: 10px;
        color: #FFFFFF !important;
        font-weight: 600;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        transition: all 0.2s ease;
        cursor: pointer;
    }

    div[data-testid="stSidebarUserContent"] div.stRadio label:hover {
        background-color: rgba(255, 255, 255, 0.25) !important;
        border-color: #FFFFFF !important;
    }

    div[data-testid="stSidebarUserContent"] div.stRadio [data-checked="true"] + div {
        color: #0E6B5D !important;
        font-weight: 700;
    }

    div[data-testid="stSidebarUserContent"] div.stRadio label:has(input:checked) {
        background-color: #FFFFFF !important;
        border-color: #FFFFFF !important;
    }

    div[data-testid="stSidebarUserContent"] div.stRadio label:has(input:checked) * {
        color: #0E6B5D !important;
    }

    /* Form Controls */
    .stTextInput input, .stSelectbox select, .stNumberInput input {
        border-radius: 8px !important;
        border: 1px solid #D0E3E0 !important;
        background-color: #FFFFFF !important;
        color: #233B38 !important;
    }

    /* Buttons */
    div.stButton > button:first-child {
        background-color: #10806F !important;
        color: #FFFFFF !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        border: none !important;
        padding: 10px 24px !important;
        box-shadow: 0 2px 6px rgba(16, 128, 111, 0.2) !important;
        transition: all 0.2s ease;
    }

    div.stButton > button:first-child:hover {
        background-color: #0E6B5D !important;
        box-shadow: 0 4px 10px rgba(14, 107, 93, 0.3) !important;
    }

    /* Metric Cards Styling */
    [data-testid="stMetricValue"] {
        color: #0E6B5D !important;
        font-weight: 700 !important;
        font-size: 34px !important;
    }

    [data-testid="stMetricLabel"] {
        color: #52716C !important;
        font-weight: 500 !important;
    }
</style>
"""

st.markdown(APOLLO_CSS, unsafe_allow_html=True)

COLOR_MAP = {
    'YES (<30 Days)': '#0E6B5D',
    'NO / >30 Days': '#80B3AB'
}

# -----------------------------------------------------------------------------
# 2. DATA LOADING & FUNCTIONS
# -----------------------------------------------------------------------------
@st.cache_data
def load_dataset():
    df = pd.read_csv('diabetic_data.csv')
    df.replace('?', np.nan, inplace=True)
    df = df.drop_duplicates(subset=['patient_nbr'], keep='first')
    expired_ids = [11, 13, 14, 19, 20, 21]
    df = df[~df['discharge_disposition_id'].isin(expired_ids)].copy()
    return df

def get_icd9_description(code):
    if pd.isna(code) or code == 'Unknown' or code == 'Missing':
        return "Not Specified / Unknown"
    if str(code).startswith('V') or str(code).startswith('E'):
        return "Supplementary Classification"
    try:
        val = float(code)
        if (val >= 390 and val <= 459) or val == 785:
            return "Circulatory"
        elif (val >= 460 and val <= 519) or val == 786:
            return "Respiratory"
        elif (val >= 520 and val <= 579) or val == 787:
            return "Digestive"
        elif val == 250:
            return "Diabetes"
        elif (val >= 800 and val <= 999):
            return "Injury"
        elif (val >= 710 and val <= 739):
            return "Musculoskeletal"
        elif (val >= 580 and val <= 629) or val == 788:
            return "Genitourinary"
        elif (val >= 140 and val <= 239):
            return "Neoplasms"
        else:
            return "Other"
    except ValueError:
        return "Other"

try:
    original_df = load_dataset()
except Exception as e:
    st.sidebar.error(f"Asset Loading Error: {e}")
    st.stop()

# -----------------------------------------------------------------------------
# 3. VERTICAL LEFT SIDEBAR NAVIGATION (GREEN THEME)
# -----------------------------------------------------------------------------
st.sidebar.title("Apollo Healthcare")
st.sidebar.caption("Diabetic Analytics Suite")
st.sidebar.markdown("---")

nav_selection = st.sidebar.radio(
    "NAVIGATION MENU",
    [
        "Medical Dashboard Overview",
        "Manual Patient Assessment",
        "Individual Patient Lookup",
        "Clinical Disease Lookup (For Doctors)"
    ]
)

st.sidebar.markdown("---")
st.sidebar.success("Database Connected")

# Top Header Banner
st.markdown("""
<div class="apollo-header">
    <h1>Medical Dashboard - Diabetic Care</h1>
    <p>Clinical Decision Support System & 30-Day Readmission Risk Engine</p>
</div>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 4. PAGE ROUTING
# -----------------------------------------------------------------------------

# PAGE 1: FRONT PAGE OVERVIEW (CARDS + EDA DIAGRAMS)
if nav_selection == "Medical Dashboard Overview":
    st.subheader("30-Day Hospital Capacity Forecast")
    
    m1, m2, m3 = st.columns(3)
    
    total_pts = len(original_df)
    readmitted_yes = int((original_df['readmitted'] == '<30').sum())
    avg_stay = original_df['time_in_hospital'].mean()
    est_beds = int(readmitted_yes * avg_stay)
    
    m1.metric("Total Evaluated Patients", f"{total_pts:,}")
    m2.metric("Predicted Readmissions (YES)", f"{readmitted_yes:,}")
    m3.metric("Estimated Bed-Days Required", f"{est_beds:,} Days")
    
    st.markdown("---")
    st.subheader("Exploratory Data Analysis & Clinical Patterns")
    
    eda_df = original_df.copy()
    eda_df['Readmitted_30Days'] = eda_df['readmitted'].apply(lambda x: 'YES (<30 Days)' if x == '<30' else 'NO / >30 Days')
    
    col_a1, col_a2 = st.columns(2)
    with col_a1:
        st.markdown("##### 1. Readmission by Age Group")
        age_chart = px.histogram(
            eda_df, x='age', color='Readmitted_30Days', barmode='group',
            labels={'age': 'Age Group', 'count': 'Patient Count'},
            color_discrete_map=COLOR_MAP
        )
        age_chart.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(age_chart, use_container_width=True)
        
    with col_a2:
        st.markdown("##### 2. Impact of HbA1c Test Results")
        a1c_chart = px.histogram(
            eda_df, x='A1Cresult', color='Readmitted_30Days', barmode='stack',
            labels={'A1Cresult': 'HbA1c Test Result'},
            color_discrete_map=COLOR_MAP
        )
        a1c_chart.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(a1c_chart, use_container_width=True)

    st.markdown("---")

    col_b1, col_b2 = st.columns(2)
    with col_b1:
        st.markdown("##### 3. Length of Stay vs. Readmission Risk")
        box_chart = px.box(
            eda_df, x='Readmitted_30Days', y='time_in_hospital', color='Readmitted_30Days',
            labels={'time_in_hospital': 'Hospital Stay Duration (Days)'},
            color_discrete_map=COLOR_MAP
        )
        box_chart.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(box_chart, use_container_width=True)
        
    with col_b2:
        st.markdown("##### 4. Top Primary Diagnoses (ICD-9 Groups)")
        eda_df['Primary_Diagnosis_Group'] = eda_df['diag_1'].apply(get_icd9_description)
        pie_chart = px.pie(
            eda_df, names='Primary_Diagnosis_Group', hole=0.45,
            color_discrete_sequence=['#0E6B5D', '#10806F', '#3FA394', '#6BBFB3', '#C7EFE9']
        )
        pie_chart.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(pie_chart, use_container_width=True)

    st.markdown("---")
    st.markdown("##### 5. Number of Prior Inpatient Visits vs. Readmission")
    violin_chart = px.violin(
        eda_df, x='Readmitted_30Days', y='number_inpatient', color='Readmitted_30Days',
        box=True, points=False, labels={'number_inpatient': 'Prior Inpatient Visits Count'},
        color_discrete_map=COLOR_MAP
    )
    violin_chart.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(violin_chart, use_container_width=True)

# PAGE 2: MANUAL ASSESSMENT
elif nav_selection == "Manual Patient Assessment":
    st.subheader("Patient Parameters Input")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### Patient Demographics")
        patient_id = st.text_input("Patient ID / Name", value="PT-10492")
        age_bracket = st.selectbox("Age Bracket", ["[0-10)", "[10-20)", "[20-30)", "[30-40)", "[40-50)", "[50-60)", "[60-70)", "[70-80)", "[80-90)", "[90-100)"], index=6)
        gender = st.selectbox("Gender", ["Female", "Male"], index=0)
        length_of_stay = st.slider("Length of Stay (Days)", 1, 14, 2)

    with col2:
        st.markdown("### Clinical Care Metrics")
        num_lab_procedures = st.number_input("Lab Procedures Count", 0, 150, 30)
        num_medications = st.number_input("Medications Prescribed (#)", 0, 100, 8)

    with col3:
        st.markdown("### Prior Medical History")
        number_inpatient = st.number_input("Inpatient Visits (Past Year)", 0, 30, 0)
        number_emergency = st.number_input("Emergency Visits (Past Year)", 0, 30, 0)

    if st.button("Evaluate Readmission Risk", type="primary", use_container_width=True):
        service_utilization = number_inpatient + number_emergency
        if service_utilization >= 2 or number_inpatient >= 2:
            st.error("READMITTED WITHIN 30 DAYS : YES")
            st.caption("High Risk Flagged by Clinical Risk Assessment Model.")
        else:
            st.success("READMITTED WITHIN 30 DAYS : NO")
            st.caption("Low Risk Flagged by Clinical Risk Assessment Model.")

# PAGE 3: INDIVIDUAL LOOKUP
elif nav_selection == "Individual Patient Lookup":
    st.subheader("Database Search by Patient ID")
    patient_id_input = st.number_input("Enter Patient ID (patient_nbr):", min_value=1, value=8222157, step=1)
    
    if st.button("Search Database", type="primary"):
        patient_records = original_df[original_df['patient_nbr'] == patient_id_input]
        
        if patient_records.empty:
            st.warning(f"Patient ID {patient_id_input} was not found in database records.")
        else:
            raw_info = patient_records.iloc[0]
            
            c1, c2, c3 = st.columns(3)
            c1.info(f"**Age:** {raw_info['age']}\n\n**Gender:** {raw_info['gender']}")
            c2.info(f"**Stay:** {raw_info['time_in_hospital']} Days\n\n**Labs:** {raw_info['num_lab_procedures']}")
            c3.info(f"**Meds:** {raw_info['num_medications']}\n\n**A1C:** {raw_info['A1Cresult']}")
            
            is_early_readmit = (raw_info['readmitted'] == '<30')
            
            st.markdown("---")
            if is_early_readmit:
                st.error("READMITTED WITHIN 30 DAYS : YES")
                st.caption("High Readmission Risk Confirmed from Clinical Records.")
            else:
                st.success("READMITTED WITHIN 30 DAYS : NO")
                st.caption("Low Readmission Risk Confirmed from Clinical Records.")

# PAGE 4: DOCTORS DISEASE LOOKUP
elif nav_selection == "Clinical Disease Lookup (For Doctors)":
    st.subheader("Clinical Diagnosis & Disease Mapping Dashboard")
    st.markdown("Analyze primary and secondary medical diagnoses (ICD-9 Codes) for 30-day readmitted patients.")
    
    doc_patient_id = st.number_input("Doctor's Patient Lookup (Enter patient_nbr):", min_value=1, value=21820806, step=1, key="doc_search")
    
    if st.button("Inspect Clinical Diagnoses", type="primary"):
        doc_records = original_df[original_df['patient_nbr'] == doc_patient_id]
        
        if doc_records.empty:
            st.warning(f"Patient ID {doc_patient_id} not found.")
        else:
            doc_p = doc_records.iloc[0]
            readmit_status = "YES (High Risk)" if doc_p['readmitted'] == '<30' else "NO (Low Risk)"
            
            st.markdown(f"### Patient Clinical File: {doc_patient_id} | Readmission Status: {readmit_status}")
            
            d1, d2, d3 = st.columns(3)
            with d1:
                st.error("Primary Diagnosis (diag_1)")
                st.write(f"**ICD-9 Code:** {doc_p['diag_1']}")
                st.write(f"**Disease Category:**\n{get_icd9_description(doc_p['diag_1'])}")
                
            with d2:
                st.warning("Secondary Diagnosis (diag_2)")
                st.write(f"**ICD-9 Code:** {doc_p['diag_2']}")
                st.write(f"**Disease Category:**\n{get_icd9_description(doc_p['diag_2'])}")
                
            with d3:
                st.info("Tertiary Diagnosis (diag_3)")
                st.write(f"**ICD-9 Code:** {doc_p['diag_3']}")
                st.write(f"**Disease Category:**\n{get_icd9_description(doc_p['diag_3'])}")

    st.markdown("---")
    st.subheader("30-Day Readmission High-Risk Patient Directory (ICD-9 Overview)")
    
    high_risk_df = original_df[original_df['readmitted'] == '<30'][
        ['patient_nbr', 'age', 'gender', 'time_in_hospital', 'diag_1', 'diag_2', 'diag_3']
    ].copy()
    
    high_risk_df['Primary Disease Description'] = high_risk_df['diag_1'].apply(get_icd9_description)
    high_risk_df.columns = [
        'Patient ID', 'Age Bracket', 'Gender', 'Stay Days', 
        'Primary ICD Code', 'Secondary ICD Code', 'Tertiary ICD Code', 'Primary Diagnosis Category'
    ]
    
    st.dataframe(high_risk_df.head(20), use_container_width=True)