// ADD VITAL SIGNS
function addVitals() {
    const patient_id = document.getElementById("patient_id").value;
    const blood_pressure = document.getElementById("bp").value;
    const temperature = document.getElementById("temp").value;

    fetch("/add_vital_signs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            patient_id: patient_id,
            blood_pressure: blood_pressure,
            temperature: temperature
        })
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message || data.error);
    });
}

// LOAD VITAL SIGNS
function loadVitals() {
    const pid = document.getElementById("pid").value;

    fetch(`/display_vital_signs?patient_id=${pid}`)
        .then(res => res.json())
        .then(data => {
            const list = document.getElementById("vitals");
            list.innerHTML = "";

            if (data.error) {
                list.innerText = data.error;
                return;
            }

            data.forEach(v => {
                const li = document.createElement("li");
                li.innerText = `BP: ${v.blood_pressure}   | Temp: ${v.temperature}   | recorded at:${v.recorded_at}`;
                list.appendChild(li);
            });
        });
}
