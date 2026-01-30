import logging
from workorder.models import WorkOrder, Vendor
from workorder.errors import WorkOrderAlreadyExists
from django.db import IntegrityError
from django.db import transaction

logger = logging.getLogger(__name__)


def get_or_create_vendor_service(vendor_name):
    logger.info(f"[VENDOR] Resolving vendor name='{vendor_name}'")

    vendor, created = Vendor.objects.get_or_create(
        name=vendor_name.strip()
    )

    if created:
        logger.info(f"[VENDOR] New vendor created: {vendor.name}")
    else:
        logger.info(f"[VENDOR] Existing vendor used: {vendor.name}")

    return vendor


def create_workorder_service(data):
    logger.info("[WORKORDER] Create service started")
    workorder_no = data.get("workorder_no")

    if WorkOrder.objects.filter(workorder_no=workorder_no).exists():
        logger.warning(f"[WORKORDER] Duplicate workorder_no={workorder_no}")
        raise WorkOrderAlreadyExists(
            f"Work Order '{workorder_no}' already exists"
        )

    vendor_name = data.get("vendor_name")
    vendor = get_or_create_vendor_service(vendor_name)
    try:
        workorder = WorkOrder.objects.create(
            workorder_no=workorder_no,
            workorder_name=data.get("workorder_name"),
            vendor=vendor,
            workorder_date=data.get("workorder_date"),
            approval_no=data.get("approval_no") or None,
            approval_date=data.get("approval_date") or None,
            total_cost=data.get("total_cost") or 0,
        )

        logger.info(f"[WORKORDER] Created workorder_no={workorder.workorder_no}")
        return workorder

    except IntegrityError:
        raise WorkOrderAlreadyExists(
            f"Work Order '{workorder_no}' already exists"
        )


def update_workorder_service(old_workorder_no, data):
    logger.info("[WORKORDER] Update service started")
    normalized_old_wo = old_workorder_no.replace("/", "\\")
    logger.info("[WORKORDER] Old workorder_no = %s", normalized_old_wo)


    try:
        with transaction.atomic():

            workorder = WorkOrder.objects.select_for_update().get(
                workorder_no__iexact=normalized_old_wo
            )

            new_workorder_no = data.get("workorder_no")
            logger.info("[WORKORDER] New workorder_no = %s", new_workorder_no)

            if (
                new_workorder_no != normalized_old_wo
                and WorkOrder.objects.filter(workorder_no=new_workorder_no).exists()
            ):
                raise WorkOrderAlreadyExists(
                    f"Work Order '{new_workorder_no}' already exists"
                )

          
            vendor = get_or_create_vendor_service(data.get("vendor_name"))
       
            workorder.workorder_no = new_workorder_no
            workorder.workorder_name = data.get("workorder_name")
            workorder.vendor = vendor
            workorder.workorder_date = data.get("workorder_date")
            workorder.approval_no = data.get("approval_no")
            workorder.approval_date = data.get("approval_date")
            workorder.total_cost = data.get("total_cost") or 0

            workorder.save()

            logger.info(
                "[WORKORDER] Updated successfully → %s",
                workorder.workorder_no
            )

            return workorder

    except WorkOrder.DoesNotExist:
        raise WorkOrderAlreadyExists(
            f"Work Order '{old_workorder_no}' does not exist"
        )
