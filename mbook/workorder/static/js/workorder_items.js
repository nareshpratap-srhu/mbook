$(document).ready(function () {

    function generateItemNo(lastItemNo) {
        return lastItemNo ? parseInt(lastItemNo) + 1 : 1;
    }

    // ====== Toggle parent item dropdown ======
    $('#is_child').on('change', function () {
        if (this.checked) {
            $('#parentItemDiv').removeClass('d-none');
            $('#is_parent').prop('checked', false);
        } else {
            $('#parentItemDiv').addClass('d-none');
        }
    });

    $('#is_parent').on('change', function () {
        if (this.checked) {
            $('#is_child').prop('checked', false);
            $('#parentItemDiv').addClass('d-none');
        }
    });

    // ====== Auto-calculate amount ======
    $('[name="quantity"], [name="rate"]').on('input', function () {
        let qty = parseFloat($('[name="quantity"]').val()) || 0;
        let rate = parseFloat($('[name="rate"]').val()) || 0;
        $('[name="amount"]').val((qty * rate).toFixed(2));
    });

    
    // ====== Open modal for new item ======
    window.openWorkOrderItemModal= function () {
        $("#workOrderItemForm")[0].reset();
        $("#item_id").val("");
        $("#parentItemDiv").addClass('d-none');
        $("#workOrderItemModalLabel").text("Add Items Under Current Workorder");
        $("#submitItemBtn").text("Add");
       

        let lastItemNo = parseInt("{{ last_item_no|default:'0' }}") || 0;
        let currentItemNoField = $('[name="item_no"]');
        if (!currentItemNoField.val()) {
            currentItemNoField.val(generateItemNo(lastItemNo));
        }
         $("#workOrderItemModal").modal("show");
    }

    // ====== Edit item ======
    window.editItem = function (rowData) {
        $("#item_id").val(rowData.id);
        $('[name="item_no"]').val(rowData.item_no);
        $('[name="description"]').val(rowData.description);
        $('[name="unit"]').val(rowData.unit_id);
        $('[name="quantity"]').val(rowData.quantity);
        $('[name="rate"]').val(rowData.rate);
        $('[name="amount"]').val((rowData.quantity * rowData.rate).toFixed(2));

        $('#is_parent').prop('checked', rowData.is_parent);
        $('#is_child').prop('checked', rowData.is_child);

        if (rowData.is_child) {
            $('#parentItemDiv').removeClass('d-none');
            $('#parent_item_id').val(rowData.parent_id);
        } else {
            $('#parentItemDiv').addClass('d-none');
        }

        $("#workOrderItemModalLabel").text("Edit WorkOrder Item");
        $("#submitItemBtn").text("Update");
        $("#workOrderItemModal").modal("show");
    }

    
    // ====== Submit form via AJAX ======
    $('#workOrderItemForm').on('submit', function(e) {
        e.preventDefault();
        console.log("submit called")
        let formData = $(this).serialize();
        $('#form-errors').addClass('d-none').html('');
        $('#form-success').addClass('d-none').html('');

        $.ajax({
            url: `/save-workorder-items`,
            type: 'POST',
            data: formData,
            headers: {'X-CSRFToken': $('[name="csrfmiddlewaretoken"]').val()},
            success: function(response) {
                if (response.success) {
                    $('#form-success').removeClass('d-none').html('Item saved successfully.');

                    // ✅ Reset form
                    $('#workOrderItemForm')[0].reset();
                    $('#parentItemDiv').addClass('d-none');

                    table.setData(); 

                    setTimeout(function () {
                        $('#form-success').fadeOut(300, function () {
                            $(this).addClass('d-none').show().html('');
                        });
                    }, 5000);

                } else {
                    showErrors(response.errors || response.error);
                }
            },
            error: function(xhr, status, error) {
                let errors = "Something went wrong";

                if (xhr.responseJSON) {
                    errors = xhr.responseJSON.errors || xhr.responseJSON.error;
                }

                showErrors(errors);

            }
        });
    });


    function showErrors(errors) {
        let html = '<div class="alert alert-danger"><ul>';
        
        if (Array.isArray(errors)) {
            errors.forEach(err => {
                html += `<li>${err}</li>`;
            });
        } else {
            html += `<li>${errors}</li>`;
        }
    
        html += '</ul></div>';
    
        $('#form-errors').html(html).show();
    }

});
