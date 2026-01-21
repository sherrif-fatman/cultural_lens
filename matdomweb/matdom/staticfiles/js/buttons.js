
    document.addEventListener('DOMContentLoaded', function() {
        // Select all CTA buttons by class name
        const ctaButtons = document.querySelectorAll('.cta-button');

        // Loop through each button and add an event listener
        ctaButtons.forEach(function(button) {
            button.addEventListener('click', function() {
                // Redirect to the target URL
                window.location.href = "https://www.healthsolutions.shop/index.php?route=product/product&product_id=526&pac=HSS1x";
            });
        });
    });

   
