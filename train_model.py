import pandas as pd
import pickle

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import LinearRegression

# Load CSV
car = pd.read_csv("Cleaned_Car_data.csv")

# Remove unwanted column
if "Unnamed: 0" in car.columns:
    car = car.drop(columns=["Unnamed: 0"])

# Features
X = car[
    [
        "car_name",
        "brand",
        "model",
        "vehicle_age",
        "km_driven",
        "seller_type",
        "fuel_type",
        "transmission_type",
        "mileage",
        "engine",
        "max_power",
        "seats"
    ]
]

# Target
y = car["selling_price"]

categorical = [
    "car_name",
    "brand",
    "model",
    "seller_type",
    "fuel_type",
    "transmission_type"
]

preprocessor = ColumnTransformer(
    [
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical)
    ],
    remainder="passthrough"
)

model = Pipeline([
    ("preprocessor", preprocessor),
    ("regressor", LinearRegression())
])

model.fit(X, y)

pickle.dump(model, open("car_price_model.pkl", "wb"))

print("Model Trained Successfully!")