
import streamlit as st
import bcrypt
import re
import pickle
from tkinter import Menu
from supabase import create_client, Client
from datetime import datetime
from PIL import Image
import os 
import pandas as pd # Import pandas for the FAQ section

# --- Supabase Configuration ---
SUPABASE_URL = "https://idcnlldvlyvddbzqdrwh.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlkY25sbGR2bHl2ZGRienFkcndoIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjAzMjI1NTUsImV4cCI6MjA3NTg5ODU1NX0.StaYSqUeaqkrx6lL8S5MOOpknuvurrHKSxfY63PKonA"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)

# --- Utility Functions ---
def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def check_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed.encode())

def valid_phone(number):
    number = str(number).strip()
    return re.fullmatch(r'[6-9][0-9]{9}', number) is not None

# ---- State Initialization ----
if "logged_in" not in st.session_state: st.session_state["logged_in"] = False
if "user_id" not in st.session_state: st.session_state["user_id"] = ""
if "user_info" not in st.session_state: st.session_state["user_info"] = {}
if "just_registered" not in st.session_state: st.session_state["just_registered"] = False


# ---- Login / Registration ----
if not st.session_state["logged_in"]:
    st.title("Welcome")
    
    # If just registered, force to login screen
    if st.session_state["just_registered"]:
        st.success("Registered successfully! Please login now.")
        mode = "Login"
    else:
        # User is not logged in and didn't just register, show radio button
        mode = st.radio("Login or Register", ["Login", "Register"])

    if mode == "Register":
        user_id = st.text_input("User ID")
        mobile_number = st.text_input("Mobile Number", max_chars=10)
        password = st.text_input("Password", type="password")
        location = st.text_input("Location")
        registered_on = st.date_input("Date Registered", datetime.now().date())
        if st.button("Register"):
            if not user_id:
                st.error("User ID is required!")
            elif not valid_phone(mobile_number):
                st.error("Enter a valid 10-digit Indian mobile number starting with 6, 7, 8, or 9.")
            elif len(password) < 4:
                st.error("Password should be at least 4 characters for demo.")
            else:
                exists = supabase.table("users").select("id").eq("user_id", user_id).execute().data
                if exists:
                    st.error("User ID already exists. Please use a different User ID.")
                else:
                    data = {
                        "user_id": user_id,
                        "mobile_number": mobile_number,
                        "password": hash_password(password),
                        "location": location,
                        "registered_on": str(registered_on),
                    }
                    supabase.table("users").insert(data).execute()
                    # Set flag for redirect to login and rerun
                    st.session_state["just_registered"] = True
                    st.rerun() # Use st.rerun() to apply the state change
    
    if mode == "Login":
        user_id = st.text_input("User ID")
        password = st.text_input("Password", type="password")
        if st.button("Login"):
            resp = supabase.table("users").select("*").eq("user_id", user_id).execute()
            user = resp.data[0] if resp.data else None
            if not user:
                st.error("No such user. Please register.")
            elif not check_password(password, user["password"]):
                st.error("Wrong password.")
            else:
                st.session_state["logged_in"] = True
                st.session_state["user_id"] = user_id
                st.session_state["user_info"] = user
                st.session_state["just_registered"] = False # Clear flag after successful login
                st.success("Successfully logged in!")
                st.rerun()

# ---- Post-login Main Interface ----
else:
    # --- Model Loading (Runs only if logged in) ---
    model_files = {
        "crop_model": "models/rf_crop_recommendation_model.pkl",
        "le_crop": "encoders/crop_label_encoder.pkl",
        "yield_model": "models/yield_model.pkl",
        "price_model": "models/rf_price_model.pkl",
        "fertilizer_model": "models/fertilizer_model.pkl"
    }

    def load_pickle_model(filename):
        try:
            if not os.path.exists(filename):
                st.error(f"File not found: {filename}. Please put all your model files in the app folder."); st.stop()
            with open(filename, "rb") as f:
                return pickle.load(f)
        except Exception as e:
            st.error(f"Error loading {filename}: {e}"); st.stop()

    for key, file in model_files.items():
        if key not in st.session_state:
            st.session_state[key] = load_pickle_model(file)

    # --- Main Menu ---
    menu = st.sidebar.radio("Menu", [
        "Home", "Profile", "FAQ", "About Us", "Logout"
    ])
    
    if menu == "Home":
        img_path = "Image.jpg"
        if os.path.exists(img_path):
            img = Image.open(img_path)
            st.image(img, use_column_width=True)
        else:
            st.warning(f"Image file not found: {img_path}")

        st.markdown(
            '<div style="font-size:25px; font-style:italic; color:#407110; margin-bottom: 30px">'
            "“Choose crops not just for today’s gain, but for tomorrow’s soil.”"
            "</div>", unsafe_allow_html=True
        )
        st.header("Get AI Recommendations")
        rec_type = st.selectbox(
            "Choose Recommendation Type",
            ["Crop Recommendation", "Price Recommendation", "Yield Recommendation", "Fertilizer Recommendation"]
        )
        if st.button("Proceed"):
            st.session_state['recommend_type'] = rec_type

        if 'recommend_type' in st.session_state:
            st.subheader(st.session_state['recommend_type'])
            rec_type = st.session_state['recommend_type']
            feature_list = []
            
            show_common_result_button = True

            if rec_type == "Crop Recommendation":
                show_common_result_button = False 
                
                st.info("Please enter all crop features used in your model training")
                try:
                    with open("encoders/region_label_encoder.pkl", "rb") as f:
                        region_encoder = pickle.load(f)
                except FileNotFoundError:
                    st.error("Error: 'encoders/region_label_encoder.pkl' not found.")
                
                if 'region_encoder' in locals():
                    regions = list(region_encoder.classes_)
                    region = st.selectbox("Region", regions)
                    n = st.number_input("Nitrogen (mean)", value=0.0)
                    p = st.number_input("Phosphorous (mean)", value=0.0)
                    k = st.number_input("Potassium (mean)", value=0.0)
                    soil_ph = st.number_input("Soil pH", value=7.0)
                    latitude = st.number_input("Latitude")
                    longitude = st.number_input("Longitude")
                    ndvi = st.number_input("NDVI")
                    
                    # History/tracking fields (to be saved)
                    st.markdown("---")
                    st.markdown("**History Tracking Details (Optional, to be saved to profile)**")
                    input_season = st.selectbox("Season", ["Kharif", "Rabi", "Whole Year", "Summer", "Autumn", "Winter"], index=0)
                    input_year = st.number_input("Year of Recommendation", min_value=2023, max_value=2030, value=datetime.now().year)
                    input_area = st.number_input("Area Size (Hectares)", min_value=0.0, format="%.2f")
                    input_notes = st.text_area("Notes")

                    feature_list = [
                        region_encoder.transform([region])[0],
                        n, p, k, soil_ph, latitude, longitude, ndvi
                    ]

                    if st.button("Get Crop Recommendation"):
                        try:
                            mdl = st.session_state["crop_model"]
                            with open("encoders/crop_label_encoder.pkl", "rb") as f:
                                crop_encoder = pickle.load(f)
                            pred_code = mdl.predict([feature_list])[0]
                            crop_name = crop_encoder.inverse_transform([pred_code])[0]
                            st.success(f"Recommended Crop: {crop_name}")
                            
                            # --- History Saving ---
                            user_id = st.session_state["user_id"]
                            supabase.table("crops_history").insert({
                                "user_id": user_id,
                                "crop_name": crop_name,
                                "season": input_season,
                                "year": input_year,
                                "area_size": input_area if input_area > 0 else None,
                                "yield_amount": None, 
                                "notes": input_notes,
                            }).execute()

                            del st.session_state['recommend_type']
                            st.rerun() # Rerun to clear form after submission

                        except Exception as e:
                            st.error(f"Prediction or History saving failed: {e}")

            elif rec_type == "Price Recommendation":
                st.info("Enter details to predict the market price for your selected commodity.")
                try:
                    with open('models/rf_price_model.pkl', 'rb') as f: price_model = pickle.load(f)
                    with open('encoders/Market_enc_price.pkl', 'rb') as f: market_enc = pickle.load(f)
                    with open('encoders/Commodity_enc_price.pkl', 'rb') as f: commodity_enc = pickle.load(f)
                    with open('encoders/Variety_enc_price.pkl', 'rb') as f: variety_enc = pickle.load(f)
                    with open('encoders/Grade_enc_price.pkl', 'rb') as f: grade_enc = pickle.load(f)
                except FileNotFoundError as e:
                    st.error(f"Missing encoder file for Price Recommendation: {e}")
                    st.stop()

                markets = list(market_enc.classes_)
                commodities = list(commodity_enc.classes_)
                varieties = list(variety_enc.classes_)
                grades = list(grade_enc.classes_)

                selected_market = st.selectbox("Select Market", markets)
                selected_commodity = st.selectbox("Select Commodity", commodities)
                st.write("*(If you don't know the variety or grade, leave them as 'UNKNOWN')*")
                if 'UNKNOWN' in varieties:
                    selected_variety = st.selectbox("Select Variety", varieties, index=varieties.index('UNKNOWN'))
                else:
                    selected_variety = st.selectbox("Select Variety", varieties)
                if 'UNKNOWN' in grades:
                    selected_grade = st.selectbox("Select Grade", grades, index=grades.index('UNKNOWN'))
                else:
                    selected_grade = st.selectbox("Select Grade", grades)

                district_lat = st.number_input("District Latitude", format="%.6f")
                district_lon = st.number_input("District Longitude", format="%.6f")
                arrival_year = st.number_input("Arrival Year", min_value=2000, max_value=2030, value=2024)
                market_code = market_enc.transform([selected_market])[0]
                commodity_code = commodity_enc.transform([selected_commodity])[0]
                variety_code = variety_enc.transform([selected_variety])[0]
                grade_code = grade_enc.transform([selected_grade])[0]
                feature_list = [
                    market_code, commodity_code, variety_code, grade_code,
                    district_lat, district_lon, arrival_year
                ]

            elif rec_type == "Yield Recommendation":
                try:
                    if "state_enc" not in st.session_state:
                        with open('encoders/state_enc.pkl', 'rb') as f: st.session_state["state_enc"] = pickle.load(f)
                    if "district_enc" not in st.session_state:
                        with open('encoders/district_enc.pkl', 'rb') as f: st.session_state["district_enc"] = pickle.load(f)
                    if "crop_enc" not in st.session_state:
                        with open('encoders/crop_enc.pkl', 'rb') as f: st.session_state["crop_enc"] = pickle.load(f)
                    if "season_enc" not in st.session_state:
                        with open('encoders/season_enc.pkl', 'rb') as f: st.session_state["season_enc"] = pickle.load(f)
                except FileNotFoundError as e:
                    st.error(f"Missing encoder file for Yield Recommendation: {e}")
                    st.stop()
                
                states = list(st.session_state["state_enc"].classes_)
                districts = list(st.session_state["district_enc"].classes_)
                crops = list(st.session_state["crop_enc"].classes_)
                seasons = list(st.session_state["season_enc"].classes_)

                state = st.selectbox("State", states)
                district = st.selectbox("District", districts)
                crop = st.selectbox("Crop", crops)
                season = st.selectbox("Season", seasons)
                year = st.number_input("Year", min_value=2000, max_value=2030, value=2023)
                feature_list = [
                    st.session_state["state_enc"].transform([state])[0],
                    st.session_state["district_enc"].transform([district])[0],
                    st.session_state["crop_enc"].transform([crop])[0],
                    year,
                    st.session_state["season_enc"].transform([season])[0]
                ]
            
            elif rec_type == "Fertilizer Recommendation":
                show_common_result_button = False 
                
                st.info("Enter all the required soil and environment features for a correct fertilizer suggestion.")

                try:
                    with open("encoders/fertilizer_encoder.pkl", "rb") as f:
                        fertilizer_encoder = pickle.load(f)
                    fert_model = st.session_state["fertilizer_model"] 
                except FileNotFoundError as e:
                    st.error(f"Missing file for Fertilizer Recommendation: {e}")
                    st.stop()

                all_classes = list(fertilizer_encoder.classes_)

                temperature = st.number_input("Temperature (°C)")
                humidity = st.number_input("Humidity (%)")
                rainfall = st.number_input("Rainfall (mm)")
                ph = st.number_input("pH")
                n = st.number_input("Nitrogen (N)")
                p = st.number_input("Phosphorus (P)")
                k = st.number_input("Potassium (K)")

                soil = st.selectbox("Soil Type", all_classes)
                crop = st.selectbox("Crop", all_classes)

                if st.button("Get Fertilizer Recommendation"):
                    try:
                        soil_code = fertilizer_encoder.transform([soil])[0]
                        crop_code = fertilizer_encoder.transform([crop])[0]
                        X_input = [temperature, humidity, rainfall, ph, n, p, k, soil_code, crop_code] 
                        pred_code = fert_model.predict([X_input])[0]
                        fert_name = fertilizer_encoder.inverse_transform([pred_code])[0]
                        st.success(f"Recommended Fertilizer: {fert_name}")
                        del st.session_state['recommend_type']
                    except Exception as e:
                        st.error(f"Prediction failed: {e}")
            
            # --- Common Prediction Button for Price and Yield ---
            if show_common_result_button:
                if st.button("Get Result"):
                    mdl = None; msg = ""
                    
                    if rec_type == "Price Recommendation":
                        mdl = st.session_state["price_model"]; msg = "Predicted price"
                        pred = mdl.predict([feature_list])
                        st.success(f"{msg}: ₹{pred[0]:.2f}")
                    elif rec_type == "Yield Recommendation":
                        mdl = st.session_state["yield_model"]; msg = "Predicted yield"
                        pred = mdl.predict([feature_list])
                        st.success(f"{msg}: {pred[0]:.2f} (in metric tons or other unit)")
                    
                    if mdl is None:
                        st.error("Model not loaded or unavailable. Please select a recommendation type and enter features.")
                    
                    if 'recommend_type' in st.session_state:
                         del st.session_state['recommend_type']

            st.markdown("---")

    elif menu == "Profile":
        st.title("Profile")
        user_info = st.session_state["user_info"]
        st.write(f"User ID: {user_info.get('user_id','')}")
        st.write(f"Mobile Number: {user_info.get('mobile_number','')}")
        st.write(f"Location: {user_info.get('location','')}")
        st.write(f"Registered on: {user_info.get('registered_on','')}")
        
        # Fetch previous crop recommendations for this user from the database
        user_id = user_info.get("user_id")
        try:
            crop_hist = supabase.table("crop_history").select("*").eq("user_id", user_id).order("id", desc=True).execute()
            crop_hist = crop_hist.data if crop_hist and crop_hist.data else []
        except Exception as e:
             st.error(f"Error fetching history: {e}")
             crop_hist = []
        
        st.markdown("### Your Previous Crop Recommendations 🌾")
        if crop_hist:
            for r in crop_hist:
                st.write(
                    f"- **Crop:** {r['crop_name']} | **Season:** {r['season']} | **Year:** {r['year']} | "
                    f"**Area Size:** {r.get('area_size', 'N/A')} | **Yield:** {r.get('yield_amount', 'N/A')} | "
                    f"**Notes:** {r.get('notes','None')}"
                )
            st.markdown("---") # Added a separator after the list
        else:
            st.info("No previous crop recommendations found.")
        
    elif menu == "FAQ":
        ## FAQ Loading Logic
        st.title("FAQ")
        try:
            # Assuming 'FAQ - Sheet1.csv' is in the same directory as the app
            faq_df = pd.read_csv("FAQ - Sheet1.csv")
            for idx, row in faq_df.iterrows():
                st.markdown(f"**Q: {row['Question']}**")
                st.write(f"A: {row['Answer']}")
                st.markdown("---")
        except Exception as e:
            st.error(f"Could not load FAQ. Please ensure 'FAQ - Sheet1.csv' is in the correct directory: {e}")
        
    elif menu == "About Us":
        st.title("About Us")
        st.write("About the Agri-ML project and team...")
    
    elif menu == "Logout":
        st.session_state.clear()
        st.rerun()