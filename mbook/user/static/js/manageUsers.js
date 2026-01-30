$(document).ready(function () {

    /* ================= DATATABLE ================= */
    let table = $('#userTable').DataTable({
        responsive: true
    });

    table.on('order.dt search.dt draw.dt', function () {
    let info = table.page.info();

    table.column(0, { search: 'applied', order: 'applied' })
        .nodes()
        .each(function (cell, i) {
            cell.innerHTML = info.start + i + 1;
        });
    }).draw();

    /* ================= EDIT USER (FIXED) ================= */
    $(document).on("click", ".edit-btn", function () {
        let userId = $(this).data("id");

        console.log("Edit clicked for user:", userId); // DEBUG

        $.ajax({
            url: "/user/" + userId + "/",
            type: "GET",
            success: function (data) {
                $("#user_id").val(data.id);
                $("#id_full_name").val(data.full_name);
                $("#id_email").val(data.email).prop("readonly", true);
                $("#id_phone").val(data.phone);
                $("#id_is_active").prop("checked", data.is_active);
                $("input[name='department_name']").val(data.department);
                $("input[name='designation_name']").val(data.designation);

                $(".modal-title").text("Edit User");
                $("#addUserModal").modal("show");
            },
            error: function () {
                alert("Failed to load user data");
            }
        });
    });

    /* ================= ADD USER ================= */
    $(document).on("click", "[data-target='#addUserModal']", function () {
        $("#userForm")[0].reset();
        $("#user_id").val("");
        $("#id_email").prop("readonly", false);
        $(".modal-title").text("Create User");
    });

    /* ================= FORM SUBMIT ================= */
    $("#userForm").on("submit", function (e) {
        e.preventDefault();

        $.ajax({
            url: "{% url 'user:create_user' %}",
            type: "POST",
            data: $(this).serialize(),
            success: function () {
                location.reload(); // safe for now
            },
            error: function (xhr) {
                alert("Error: " + xhr.responseText);
            }
        });
    });

});


$(document).on("click", ".reset-btn", function () {
    let userId = $(this).data("id");
    let name = $(this).data("name");

    Swal.fire({
        title: "Password Reset",
        text: `Reset password for ${name} to default (123456)?`,
        icon: "warning",
        showCancelButton: true,
        confirmButtonText: "Yes, Reset"
    }).then((result) => {
        if (result.isConfirmed) {
            $.post("{% url 'user:reset_user_password' %}", {
                user_id: userId,
                csrfmiddlewaretoken: "{{ csrf_token }}"
            })
            .done(function (res) {
                Swal.fire("Success", res.message, "success");
            })
            .fail(function (xhr) {
                Swal.fire("Error", xhr.responseJSON.message, "error");
            });
        }
    });
});