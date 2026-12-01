import sqlite3
import pandas as pd
import streamlit as st

@st.cache_data
def load_data():
    conn = sqlite3.connect('data/database.db', check_same_thread=False)
    query = """
        SELECT 
            d.household_id, d.quarter, d.income_before_taxes, d.age, d.family_size, 
            d.num_earners, d.num_vehicles, d.region, d.sex, d.marital_status, 
            d.race, d.housing_tenure, d.education_level,
            s.annual_amount,
            c.category_name, c.expense_type
        FROM demographics d
        JOIN spending s ON d.household_id = s.household_id
        JOIN categories c ON s.category_id = c.category_id
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df