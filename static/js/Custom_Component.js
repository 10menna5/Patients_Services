const template = document.createElement("template");
template.innerHTML = `
  <h2 id="operation"></h2>

  <input type="text" class="username" placeholder="Username">
  <input type="password" class="password" placeholder="Password">

  <button id="actionBtn"></button>
  <p class="error"></p>
`;

class DichirLogin extends HTMLElement {

  static get observedAttributes() {
    return ["title", "action"];
  }

  connectedCallback() {
    this.appendChild(template.content.cloneNode(true));
    this.render();
//    console.log("Found button:", btn);

    this.querySelector("#actionBtn")
      .addEventListener("click", () => this.callAction());
  }

  render() {
    this.querySelector("#operation").textContent =
      this.getAttribute("title");

    this.querySelector("#actionBtn").textContent =
      this.getAttribute("title");
  }

 callAction() {
  const username = this.querySelector(".username").value.trim();
  const password = this.querySelector(".password").value.trim();
  const errorEl = this.querySelector(".error");

  if (!username || !password) {
    errorEl.textContent = "Username and password are required";
    return;
  }

  const action = this.getAttribute("action");

  if (typeof window[action] === "function") {
    window[action](username, password)
      .then(data => {
        if (data.error) {
          errorEl.textContent = data.error;
          return;
        }

        localStorage.setItem("user", JSON.stringify(data));
        window.location.href = "/dashboard";
      })
      .catch(() => {
        errorEl.textContent = "Request failed";
      });
  }
}
}

customElements.define("dichir-login", DichirLogin);