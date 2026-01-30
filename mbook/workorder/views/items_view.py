from django.shortcuts import get_object_or_404, render
from django.http import JsonResponse
from workorder.models import WorkOrder, WorkOrderItem
from workorder.services.workorderItems_service import WorkOrderItemsService,WorkOrderService,save_or_update_item
from workorder.services import workorderItems_service as item_service
from workorder.errors import json_error_response
from urllib.parse import unquote
import logging

logger = logging.getLogger(__name__)


def workorder_items_page(request, workorder_no):
    workorder_no = unquote(workorder_no)
    try:
        workorder, units = item_service.WorkOrderService.get_workorder_with_units(workorder_no)
        parent_items = WorkOrderItem.objects.filter(workorder=workorder, is_parent=True)
    
        last_item = WorkOrderItem.objects.filter(workorder=workorder, is_parent=True).order_by('-id').first()
        last_item_no = int(last_item.item_no) if last_item else 0
        return render(
            request,
            "workorder_items.html",
            {
                "workorder": workorder,
                "units": units,
                "parent_items": parent_items,
                "last_item_no": last_item_no,
            }
        )

    except Exception as e:
        return json_error_response(
            message="Unable to load work order page",
            status=500,
            error=e
        )


def workorder_items_data(request, workorder_no):
    workorder_no = unquote(workorder_no)
    try:
        data = item_service.WorkOrderItemsService.get_workorder_items_data(workorder_no)
        return JsonResponse(data, safe=False)

    except Exception as e:
        return json_error_response(
            message="Unable to fetch work order items",
            status=500,
            error=e
        )


def save_workorder_item(request):
    workorder_no = request.POST.get("workorder_no")
    workorder_no = unquote(workorder_no).replace("/", "\\")
    logger.info("Work order no : %s",workorder_no)
    if not workorder_no:
        return JsonResponse(
            {"success": False, "errors": ["Workorder number missing"]},
            status=400
        )
    
    try:
        workorder = get_object_or_404(WorkOrder, workorder_no=workorder_no)
        item = save_or_update_item(request.POST, workorder)
        return JsonResponse({"success": True, "item_id": item.id})

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=400)
