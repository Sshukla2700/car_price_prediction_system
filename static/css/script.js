document.addEventListener("DOMContentLoaded", function () {

    const brandSelect = document.getElementById("brand");
    const modelSelect = document.getElementById("model");
    const carNameSelect = document.getElementById("car_name");
    const form = document.getElementById("predictForm");
    const prediction = document.getElementById("prediction");
    const carImage = document.getElementById("carImage");

    // ==========================
    // Load Models
    // ==========================

    function loadModels(brand) {

        console.log("Loading Models:", brand);

        fetch("/get_models/" + encodeURIComponent(brand))
        .then(response => response.json())
        .then(data => {

            console.log(data);

            modelSelect.innerHTML = "";

            if (!data.models || data.models.length === 0) {

                modelSelect.innerHTML =
                "<option value=''>No Model Found</option>";

                carNameSelect.innerHTML =
                "<option value=''>No Car Name Found</option>";

                return;
            }

            data.models.forEach(function(model){

                let option = document.createElement("option");

                option.value = model;
                option.textContent = model;

                modelSelect.appendChild(option);

            });

            loadCarNames(brand, modelSelect.value);

        })
        .catch(error => {

            console.log(error);

        });

    }

    // ==========================
    // Load Car Names
    // ==========================

    function loadCarNames(brand, model){

        console.log("Loading Car Names:", brand, model);

        fetch("/get_car_names/" +
            encodeURIComponent(brand) + "/" +
            encodeURIComponent(model))

        .then(response => response.json())

        .then(data=>{

            console.log(data);

            carNameSelect.innerHTML="";

            if(!data.names || data.names.length===0){

                carNameSelect.innerHTML =
                "<option value=''>No Car Name Found</option>";

                return;

            }

            data.names.forEach(function(name){

                let option=document.createElement("option");

                option.value=name;
                option.textContent=name;

                carNameSelect.appendChild(option);

            });

        })

        .catch(error=>{

            console.log(error);

        });

    }

    // ==========================
    // Brand Change
    // ==========================

    brandSelect.addEventListener("change",function(){

        let image=this.value.toLowerCase();

        carImage.src="/static/images/"+image+".png";

        loadModels(this.value);

    });

    // ==========================
    // Model Change
    // ==========================

    modelSelect.addEventListener("change", function () {

    loadCarNames(
        brandSelect.value,
        modelSelect.value
    );

});

    // ==========================
    // First Time Load
    // ==========================

    if(brandSelect.value!=""){

        loadModels(brandSelect.value);

    }

    // ==========================
    // Prediction
    // ==========================

    form.addEventListener("submit",function(e){

        e.preventDefault();

        let formData=new FormData(form);

        prediction.innerHTML=`
        <div class="spinner-border text-primary"></div>
        <br>
        Predicting...
        `;

        fetch("/predict",{

            method:"POST",

            body:formData

        })

        .then(response=>response.json())

        .then(result=>{

            prediction.innerHTML=`

            <div class="card shadow-lg p-4">

                <h2 class="text-success">

                ₹ ${Number(result.price).toLocaleString("en-IN")}

                </h2>

                <hr>

                <h4>

                ⭐ AI Resale Score

                </h4>

                <div class="progress mb-3">

                    <div
                    class="progress-bar bg-success"
                    style="width:${result.score}%">

                    ${result.score}%

                    </div>

                </div>

                <h5>

                🤖 ${result.recommendation}

                </h5>

                <h6>

                📈 ${result.trend}

                </h6>

            </div>

            `;

        })

        .catch(error=>{

            console.log(error);

            prediction.innerHTML=`

            <div class="alert alert-danger">

            Prediction Failed

            </div>

            `;

        });

    });

});