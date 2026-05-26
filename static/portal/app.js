const navToggle = document.querySelector(".nav-toggle");
const nav = document.querySelector(".site-nav");

if (navToggle && nav) {
  navToggle.addEventListener("click", () => nav.classList.toggle("open"));
}

document.querySelectorAll(".message").forEach((message) => {
  setTimeout(() => {
    message.style.opacity = "0";
    message.style.transform = "translateY(-8px)";
  }, 4500);
});
