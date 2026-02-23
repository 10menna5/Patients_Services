
function showLogin() {
    document.getElementById("login-box").style.display = "block";
    document.getElementById("signup-box").style.display = "none";
}

function showSignup() {
    document.getElementById("login-box").style.display = "none";
    document.getElementById("signup-box").style.display = "block";
}


function login(username, password) {
  return fetch("/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password })
  })
  .then(res => res.json());
}

// SIGNUP
function signup(username, password) {
  return fetch("/signup", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password })
  })
  .then(res => res.json());
}
