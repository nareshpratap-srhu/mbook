from django.urls import path
from workorder.views import workorder_view as wo_views
from workorder.views import items_view as item_views

app_name = "workorder"

urlpatterns = [
    path("dashboard", wo_views.dashboard, name="dashboard"),
    path("workorders", wo_views.workorders, name="workorders"),
    path("workorders-data/", wo_views.workorder_data, name="workorder_data"),
    path("create-workorder/", wo_views.create_workorder_ajax, name="create_workorder"),
    path("update-workorder/<path:workorder_no>/", wo_views.update_workorder_ajax,name="update_workorder"),

    path('workorder-items/<path:workorder_no>/', item_views.workorder_items_page, name='workorder_items_page'),
    path('workorder-items-data/<path:workorder_no>/', item_views.workorder_items_data, name='workorder_items_data'),
    path('save-workorder-items', item_views.save_workorder_item, name='save_workorder_item'),
]