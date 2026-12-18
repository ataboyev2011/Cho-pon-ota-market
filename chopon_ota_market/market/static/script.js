
document.addEventListener("DOMContentLoaded", function () {

    // Xabarlarni avtomatik yo'qotish
    const messages = document.querySelectorAll(".message");

    messages.forEach(function (message) {
        setTimeout(function () {
            message.style.opacity = "0";
            setTimeout(function () {
                message.remove();
            }, 500);
        }, 3500);
    });

    // Sayt navigatsiyasidagi havolalar
    document.querySelectorAll('a[href^="#"]').forEach(function (link) {
        link.addEventListener("click", function (event) {
            const target = document.querySelector(this.getAttribute("href"));

            if (target) {
                event.preventDefault();
                target.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });
            }
        });
    });

});
