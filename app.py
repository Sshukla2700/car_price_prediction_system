from flask import Flask, render_template, request, jsonify
import pandas as pd
import pickle

app = Flask(__name__)

# ==========================
# Load AI Model
# ==========================

model = pickle.load(open("car_price_model.pkl", "rb"))

# ==========================
# Load Dataset
# ==========================

car = pd.read_csv("Cleaned_Car_data.csv")
print(car[["brand", "model", "car_name"]].head(20))
print(car.columns.tolist())

# Remove duplicate rows
car = car.drop_duplicates()

# ==========================
# Dropdown Data
# ==========================

brands = sorted(car["brand"].dropna().unique())
fuel_types = sorted(car["fuel_type"].dropna().unique())
seller_types = sorted(car["seller_type"].dropna().unique())
transmissions = sorted(car["transmission_type"].dropna().unique())

# ==========================
# Home Page
# ==========================

@app.route("/")
def home():

    return render_template(
        "index.html",
        brands=brands,
        fuel_types=fuel_types,
        seller_types=seller_types,
        transmissions=transmissions
    )

# ==========================
# Get Models by Brand
# ==========================

@app.route("/get_models/<brand>")
def get_models(brand):

    print("="*40)
    print("Brand Received:", brand)

    print("Available Brands:")
    print(car["brand"].unique()[:20])

    filtered = car[
        car["brand"].astype(str).str.strip().str.lower()
        ==
        brand.strip().lower()
    ]

    print("Rows Found:", len(filtered))

    models = sorted(
        filtered["model"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    print("Models:", models)

    return jsonify(models=models)

@app.route("/get_car_names/<brand>/<model>")
def get_car_names(brand, model):

    names = sorted(
        car[
            (car["brand"] == brand) &
            (car["model"] == model)
        ]["car_name"]
        .dropna()
        .unique()
        .tolist()
    )

    return jsonify(names=names)


# ==========================
# Prediction Function
# ==========================

@app.route("/predict", methods=["POST"])
def predict():
        # ==========================
    # Get Form Data
    # ==========================

    car_name = request.form.get("car_name")
    brand = request.form.get("brand")
    model_name = request.form.get("model")

    vehicle_age = int(request.form.get("vehicle_age"))
    km_driven = int(request.form.get("km_driven"))

    seller_type = request.form.get("seller_type")
    fuel_type = request.form.get("fuel_type")
    transmission_type = request.form.get("transmission_type")

    mileage = float(request.form.get("mileage"))
    engine = int(request.form.get("engine"))
    max_power = float(request.form.get("max_power"))
    seats = int(request.form.get("seats"))

    # ==========================
    # Create Input DataFrame
    # ==========================

    input_df = pd.DataFrame([{

        "car_name": car_name,
        "brand": brand,
        "model": model_name,
        "vehicle_age": vehicle_age,
        "km_driven": km_driven,
        "seller_type": seller_type,
        "fuel_type": fuel_type,
        "transmission_type": transmission_type,
        "mileage": mileage,
        "engine": engine,
        "max_power": max_power,
        "seats": seats

    }])

    # ==========================
    # AI Prediction
    # ==========================
    print("\n===== INPUT DATA =====")
    print(input_df)
    print("======================")

    prediction = float(model.predict(input_df)[0])

    # ==========================
    # AI Resale Score
    # ==========================

    score = 100

    if vehicle_age > 8:
        score -= 20

    if km_driven > 80000:
        score -= 20

    if seller_type.lower() != "individual":
        score -= 10

    if fuel_type.lower() == "diesel":
        score += 5

    score = max(0, min(score, 100))

    # ==========================
    # AI Recommendation
    # ==========================

    if score >= 85:
        recommendation = "Excellent Choice"

    elif score >= 70:
        recommendation = "Good Value"

    elif score >= 50:
        recommendation = "Average Deal"

    else:
        recommendation = "Not Recommended"

    # ==========================
    # Market Trend
    # ==========================

    if prediction >= 1500000:
        trend = "High Demand"

    elif prediction >= 700000:
        trend = "Medium Demand"

    else:
        trend = "Low Demand"

    # ==========================
    # Return JSON
    # ==========================

    return jsonify({

        "price": round(prediction, 2),
        "score": score,
        "recommendation": recommendation,
        "trend": trend

    })
# ==========================
# Error Handling
# ==========================

@app.errorhandler(404)
def page_not_found(error):

    return jsonify({
        "error": "Page Not Found"
    }), 404


@app.errorhandler(500)
def internal_server_error(error):

    return jsonify({
        "error": "Internal Server Error"
    }), 500


# ==========================
# Run Application
# ==========================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )