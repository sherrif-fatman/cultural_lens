document.addEventListener("DOMContentLoaded", function() {
    const phrases = document.querySelectorAll('.fade-in-up');
    phrases.forEach((phrase, index) => {
        setTimeout(() => {
            phrase.classList.add('visible');
        }, index * 300); // Delay each phrase by 300ms
    });
});