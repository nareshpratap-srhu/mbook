from django.shortcuts import get_object_or_404
from workorder.models import WorkOrder, WorkOrderItem,Unit
from django.db import transaction


class WorkOrderService:

    @staticmethod
    def get_workorder_with_units(workorder_no: str):
        workorder = get_object_or_404(
            WorkOrder,
            workorder_no=workorder_no
        )

        units = Unit.objects.filter(
            is_active=True
        ).order_by("measurement_unit")

        return workorder, units



class WorkOrderItemsService:

    @staticmethod
    def get_workorder_items_data(workorder_no: str):

        workorder = get_object_or_404(
            WorkOrder,
            workorder_no=workorder_no
        )

        items = WorkOrderItem.objects.filter(
            workorder=workorder,
            is_active=True
        )

        data = []
        for item in items:
            data.append({
                "item_no": item.item_no,
                "description": item.description,
                "unit_abbr": item.unit.abbreviation,
                "quantity": float(item.quantity),
                "rate": float(item.rate),
                "total": float(item.quantity) * float(item.rate),
            })

        return data


@transaction.atomic
def save_or_update_item(data, workorder):
    try:
        logger.info("Saving/updating work order item")

        item_id = data.get("item_id")
        unit = Unit.objects.get(id=data["unit"])

        parent = None
        if data.get("is_child"):
            parent = WorkOrderItem.objects.get(id=data["parent_item_id"])

        if item_id:
            item = WorkOrderItem.objects.select_for_update().get(id=item_id)
            logger.info(f"Updating item {item_id}")
        else:
            item = WorkOrderItem(workorder=workorder)
            logger.info("Creating new item")

        item.item_no = data["item_no"]
        item.description = data["description"]
        item.unit = unit
        item.quantity = data["quantity"]
        item.rate = data["rate"]
        item.is_parent = data.get("is_parent", False)
        item.is_child = data.get("is_child", False)
        item.parent = parent
        # item.is_new_item = not bool(item_id)

        item.save()
        logger.info("Item saved successfully")

        return item

    except Exception as e:
        logger.exception("Error while saving item")
        raise WorkOrderItemError(str(e))
