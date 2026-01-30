 setTimeout(function() {
        document.querySelectorAll('.auto-hide').forEach(alert => {
            alert.remove();
        });
    }, 5000); 


    
function togglePassword(inputId, el) {
    const input = document.getElementById(inputId);
    if (input.type === "password") {
        input.type = "text";
        el.textContent = "🙈"; // icon changes
    } else {
        input.type = "password";
        el.textContent = "👁";
    }
}