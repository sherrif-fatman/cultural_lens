$(document).ready(function () {
    // Function to get the CSRF token from the cookies
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    const csrftoken = getCookie('csrftoken');

    $('#subscriptionForm').on('submit', function (e) {
        e.preventDefault();

        const formData = $(this).serialize();

        $.ajax({
            type: 'POST',
            // Use the relative URL because FORCE_SCRIPT_NAME appends the prefix
            url: 'api/subscribe/',  
            data: formData,
            headers: { 'X-CSRFToken': csrftoken },
            success: function (response) {
                // Clear the form
                $('#subscriptionForm')[0].reset();

                // Check the message and apply styling
                let message = response.message;
                let messageClass = 'bg-green-500';  // Default to green

                if (message === 'This email is already subscribed.') {
                    messageClass = 'bg-red-500';  // Red if already subscribed
                } else if (message === 'Subscription successful!') {
                    messageClass = 'bg-green-500';  // Green for success
                } else if (message === 'Your details have been submitted.') {
                    messageClass = 'bg-green-500';  // Green for this specific case
                } else {
                    messageClass = 'bg-green-500';  // Default to green
                }

                // Display success message using response from the server
                $('#message').html('<div class="' + messageClass + ' text-white p-4 rounded-md">' + message + '</div>');
            },
              error: function (xhr, status, error) {
                  // Handle error
                  const errorMsg = xhr.responseJSON ? xhr.responseJSON.message : 'An error occurred.';
                  $('#message').html('<div class="bg-green-500 text-white p-4 rounded-md">' + errorMsg + '</div>');
              }
        });
    });
});

