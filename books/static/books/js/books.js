document.addEventListener('DOMContentLoaded', function () {

    // Show a message when Books page loads
    console.log('Welcome to BookLoop Books!');

    // Confirm before leaving the book form
    const bookForm = document.querySelector('.form-container form');

    if (bookForm) {
        bookForm.addEventListener('submit', function () {
            console.log('Book form submitted successfully.');
        });
    }

});