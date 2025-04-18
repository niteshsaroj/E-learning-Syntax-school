// window.addEventListener("load", function () {
//     const loader = document.getElementById("loader");
//     const content = document.getElementById("content");

//     loader.style.display = "none";
//     content.classList.remove("hidden");
// });

window.addEventListener('load', () => {
    document.getElementById("loader").classList.add("hidden");
    document.getElementById("leaderboard").classList.remove("hidden");
})
