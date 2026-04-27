
from apps.client_user.models.fabric.mes_cutting_lot_plan_marker_layers import MesCuttingLotPlanMarkerLayers
from apps.client_user.models.fabric.mes_cutting_lot_plan_mas import MesCuttingLotPlanMas

# services/common_service.py
from django.db.models import Max

def get_max_lay_no(style_id=None, fabric_id=None, part_id=None, gmt_color_id=None):

    filters = {}

    if style_id:
        filters["lot_plan_mas_id__style_id"] = style_id

    if fabric_id:
        filters["lot_plan_mas_id__fabric_id"] = fabric_id

    if part_id:
        filters["lot_plan_mas_id__part_id"] = part_id

    if gmt_color_id:
        filters["lot_plan_mas_id__gmt_color_id"] = gmt_color_id

    max_no = MesCuttingLotPlanMarkerLayers.objects.filter( **filters).aggregate(max_no=Max("lay_no"))["max_no"]

    return max_no or 0

def get_max_lot_plan_no():


    max_no = MesCuttingLotPlanMas.objects.aggregate(max_no=Max("lot_plan_no"))["max_no"]

    return max_no + 1 or 1