//// ADD PATIENT

function addPatient() {
  const name = document.getElementById("name").value.trim();
  const phone = document.getElementById("phone").value.trim();
  const notes = document.getElementById("notes").value.trim();

  if (!name || !phone) {
    alert("Name and phone are required");
    return;
  }
  fetch("/new_patient", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, phone, notes })
  })
  .then(res => res.json())
  .then(data => {
    if (data.error) {
      alert("Error: " + data.error);
    } else if (data.message) {
      alert(data.message);
    } else {
      alert("Something went wrong");
    }
  })
  .catch(err => {
    console.error(err);
    alert("Request failed");
  });
}

// LOAD PATIENTS LIST
function loadPatients() {
    fetch("/list_patients")
        .then(res => res.json())
        .then(data => {
            const list = document.getElementById("patients");
            list.innerHTML = "";

            data.forEach(p => {
                const li = document.createElement("li");
                li.innerText = `ID: ${p.id} | ${p.name} | ${p.phone}`;
                list.appendChild(li);
            });
        });
}
