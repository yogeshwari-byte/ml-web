1. 🌾 Crop Recommendation System

## 📘 Overview
This project is a **Crop Recommendation System** that leverages **machine learning** to help farmers make informed decisions about **crop selection, fertilizer application, price predictions, and yield estimation**.  
The system uses **location-specific data** to provide tailored suggestions, helping maximize **productivity and profitability**.  
A simple **Streamlit-based frontend** ensures accessibility and ease of use for farmers.

---

## 🚀 Features

### 🌱 Crop Recommendation
Suggests the most suitable crop for the farmer’s location and field conditions.

### 💧 Fertilizer Recommendation
Recommends the best fertilizer combination based on soil attributes and the selected crop.

### 💰 Price Prediction
Provides market price estimates for crops, considering the local context.

### 📊 Yield Prediction
Forecasts the expected crop yield using geographic and input features.

### 🧑‍🌾 Farmer-Friendly Frontend
A clean, intuitive interface designed for ease of use by farmers, with clear instructions and results display.

---

## 🛠️ Tech Stack

| Component | Technology |
|------------|-------------|
| **Programming Language** | Python |
| **Libraries** | Pandas, NumPy, Scikit-learn, Pickle |
| **Interface** | Streamlit (Simple Web App) |
| **Data Source** | CSV Files (Location-Specific Training Data) |

---

## 🗂️ Project Structure

my-crop-recommendation/
├── app/
├── faq/
├── images/
├── notebooks/
├── README.md
├── requirements.txt
├── .gitignore

2.Download Dataset and Models

Since the data files are large, they are stored separately on Google Drive.
Download them from the following link and place them in the appropriate folders (data/, models/, encoders/):

🔗 Google Drive Link:- https://drive.google.com/drive/folders/1ZLrWgYLWsGVulKEYKbOKlUuSAMRVfcqE?usp=sharing

After downloading:
- Place datasets in a new `data/` folder
- Place trained models in a new `models/` folder
- Place encoder files in a new `encoders/` folder


3.Run the Application

After setting up everything, launch the Streamlit web app using:
             streamlit run app/main.py
Then open the local URL displayed in your terminal (usually http://localhost:8501/).
