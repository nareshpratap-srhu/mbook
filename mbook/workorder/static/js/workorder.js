console.log("WorkOrder JS Loaded");

// ===== TABLE =====
var table = new Tabulator("#workorder-table", {
    layout: "fitColumns",
    height: "300px",
    ajaxURL: "/workorders-data/",
    index: "workorder_no",
    placeholder: "No Work Orders Available",
    columns: [
        {title: "Sr No", formatter: "rownum", width: 80, hozAlign: "center"},
        {title: "Work Order No", field: "workorder_no", hozAlign: "center"},
        {title: "Date of Workorder", field: "workorder_date", hozAlign: "center"},
        {title: "Name of Work", field: "workorder_name", widthGrow: 3},
        {title: "Vendor Name", field: "vendor", hozAlign: "center"},
        {title: "Approval No", field: "approval_no", hozAlign: "center"},
        {title: "Date of Approval", field: "approval_date", hozAlign: "center"},
        {
            title: "Cost",
            field: "total_cost",
            hozAlign: "center",
            formatter: "money",
            formatterParams: { precision: 2 }
        },
        {title: "Status", field: "status", hozAlign: "center"},
        {
            title: "Action",
            hozAlign: "center",
            formatter: function (cell) {
                const rowData = cell.getRow().getData();
                if (rowData.status === "cancelled" || rowData.status === "completed") {
                return ""; 
                }
                return `<button class="btn btn-sm btn-primary edit-btn">
                            Edit
                        </button>`;
            },
            cellClick: function (e, cell) {
                editWorkOrder(cell.getRow());
            }
        }
    ],
});


function openCreateWorkOrderModal() {
    isEdit = false;
    $("#old_workorder_no").val("");
    $("#workOrderItemsBtnContainer").hide()

    $("#workOrderModalLabel").text("Add New Work Order");
    $("#submitWorkOrderBtn").text("Save");

    $("#workOrderForm")[0].reset();
    $("#old_workorder_no").val("");

    $("#workOrderModal").modal("show");
}


function editWorkOrder(workorderNo) {
    isEdit = true;
    let row = table.getRow(workorderNo); 
    
    if (!row) {
        alert("Work Order not found");
        return;
    }

    let rowData = row.getData();

    $("#old_workorder_no").val(rowData.workorder_no);
    $("input[name='workorder_no']").val(rowData.workorder_no);
    $("input[name='workorder_date']").val(formatDateForInput(rowData.workorder_date));
    $("input[name='workorder_name']").val(rowData.workorder_name);
    $("input[name='vendor_name']").val(rowData.vendor);
    $("input[name='approval_no']").val(rowData.approval_no);
    $("input[name='approval_date']").val(formatDateForInput(rowData.approval_date));
    $("input[name='total_cost']").val(rowData.total_cost);

    let workOrderItemsBtnHtml = `
        <button type="button" class="btn btn-info" 
            onclick="goToWorkOrderItems('${encodeURIComponent(rowData.workorder_no)}')">
            Workorder Items
        </button>
    `;
    $("#workOrderItemsBtnContainer").html(workOrderItemsBtnHtml).show();

    $("#workOrderModalLabel").text("Update Work Order");
    $("#submitWorkOrderBtn").text("Update");

    $("#workOrderModal").modal("show");
}



function goToWorkOrderItems(workorderNo) {
    window.location.href = `/workorder-items/${workorderNo}/`;
}


function formatDateForInput(dateStr) {
    if (!dateStr) return "";

    let d = new Date(dateStr);
    if (isNaN(d)) return "";
    return d.toISOString().split("T")[0];
}


$("#workOrderForm").on("submit", function (e) {
    e.preventDefault();

    let id = encodeURIComponent($("#old_workorder_no").val());
    let url = isEdit ? `/update-workorder/${id}/` : "/create-workorder/";

    fetch(url, {
        method: "POST",
        body: new FormData(this),
        headers: {
            "X-CSRFToken": document.querySelector("[name=csrfmiddlewaretoken]").value
        }
    }).then(res => res.json())
    .then(data => {

        if (data.success) {

            // ✅ Success message
            $("#form-success").html(`
                <div class="alert alert-success">
                    ${data.message || "Saved successfully"}
                </div>
            `);

            table.replaceData();

            let newWorkorderNo = $("input[name='workorder_no']").val();
            let workOrderItemsBtnHtml = `
                <button type="button" class="btn btn-info" 
                    onclick="goToWorkOrderItems('${encodeURIComponent(newWorkorderNo)}')">
                    Workorder Items
                </button>
            `;
            $("#workOrderItemsBtnContainer").html(workOrderItemsBtnHtml).show();

            setTimeout(() => {
                $("#workOrderModal").modal("hide");
                $("#form-success").html("");
                form.reset();
                $("#old_workorder_no").val("");
                isEdit = false;
                $("#workOrderItemsBtnContainer").hide();
            }, 60000);

        } else {

            if (data.errors) {
                let errorHtml = `<div class="alert alert-danger"><ul class="mb-0">`;

                Object.keys(data.errors).forEach(field => {
                    data.errors[field].forEach(err => {
                        errorHtml += `<li>${err}</li>`;
                    });
                });

                errorHtml += `</ul></div>`;
                $("#form-errors").html(errorHtml);

            }
            else if (data.error) {
                $("#form-errors").html(`
                    <div class="alert alert-danger">
                        ${data.error}
                    </div>
                `);
            }

            setTimeout(() => {
                $("#form-errors").html("");
            }, 5000);
        }
    })
    .catch(() => {
        $("#form-errors").html(`
            <div class="alert alert-danger">
                Server error. Please try again.
            </div>
        `);

        setTimeout(() => {
                $("#form-errors").html("");
            }, 5000);
    });
});
