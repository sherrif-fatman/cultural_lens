$(document).ready(function() {
    $('#contact-form').submit(function(event) {
        event.preventDefault(); // Prevent the form from submitting the traditional way

        $.ajax({
            url: "{% url 'contact' %}",
            type: "POST",
            data: $(this).serialize(),  // Serialize form data
            success: function(response) {
                // Display success message
                $('#success-message').text(response.message).show();
                $('#contact-form')[0].reset();  // Reset the form fields
            },
            error: function(xhr) {
                // Handle error case if needed
                $('#error-message').text('There was an error sending your message. Please try again.').show();
            }
        });
    });
});
