from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt
from workorder.models import WorkOrder, Vendor
from workorder.services.workorder_services import create_workorder_service, update_workorder_service
from workorder.forms import WorkOrderForm
from workorder.errors import WorkOrderAlreadyExists
from django.db import IntegrityError
import logging

logger = logging.getLogger(__name__)


def dashboard(request):
    vendors = Vendor.objects.all()
    return render(request, "dashboard.html", {"vendors": vendors})

def workorders(request):
    vendors = Vendor.objects.all()
    return render(request, "workorders.html", {"vendors": vendors})


def workorder_data(request):
    workorders = WorkOrder.objects.select_related("vendor").order_by("-created_at")[:10]

    data = []
    for wo in workorders:
        data.append({
            "workorder_no": wo.workorder_no,
            "workorder_date": wo.workorder_date,
            "workorder_name": wo.workorder_name,
            "vendor": wo.vendor.name,
            "approval_no": wo.approval_no,
            "approval_date": wo.approval_date,
            "workorder_date": wo.workorder_date.strftime("%d %b %Y"),
            "total_cost": float(wo.total_cost),
            "status": wo.status,
        })

    return JsonResponse(data, safe=False)


@csrf_exempt
def create_workorder_ajax(request):
    logger.info("create_workorder_ajax view called")
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Invalid request"})

    form = WorkOrderForm(request.POST)

    if not form.is_valid():
        return JsonResponse({
            "success": False,
            "errors": form.errors
        })

    try:
        create_workorder_service(form.cleaned_data)
        return JsonResponse({
            "success": True,
            "message": "Work Order created successfully"
        })

    except WorkOrderAlreadyExists as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        })
        
    except Exception:
        logger.exception("WO create failed")
        return JsonResponse({
            "success": False,
            "error": "Unexpected server error. Please try again."
        })


@csrf_exempt
def update_workorder_ajax(request, workorder_no):
    logger.info("update_workorder_ajax view called")
    
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Invalid request"})

    form = WorkOrderForm(request.POST)

    if not form.is_valid():
        return JsonResponse({
            "success": False,
            "errors": form.errors
        })

    try:
        update_workorder_service(workorder_no, form.cleaned_data)

        return JsonResponse({
            "success": True,
            "message": "Work Order updated successfully"
        })

    except WorkOrderAlreadyExists as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        })

    except Exception:
        logger.exception("WO update failed")
        return JsonResponse({
            "success": False,
            "error": "Unexpected server error"
        })