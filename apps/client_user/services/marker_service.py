
from apps.client_user.models.fabric.mes_cutting_marker_mas import MesCuttingMarkerMas
from apps.client_user.serializers.fabric.mes_cutting_marker_mas_serializer import MesCuttingMarkerMasSerializer
from apps.client_user.models.fabric.cbr_po_sizewise import CbrPoSizewise
from apps.client_user.models.fabric.mes_cutting_fabric_req_mas import MesCuttingFabricReqMasModel
from apps.client_user.models.fabric.mes_cutting_ply_mas import MesCuttingPlyMasModel

from django.db.models import Value
from django.db.models.functions import Coalesce
from django.db.models import IntegerField, FloatField, CharField

from django.db.models import Sum

from apps.client_user.services.raw_query_service import RawQueryService

from django.db import connection

def get_marker_data(po_ids,style_id,gmt_color_id,fabric_id):

    rawData = MesCuttingMarkerMas.objects.filter( style_id = style_id, gmt_color_id = gmt_color_id,fabric_id = fabric_id)        
    
    if rawData :

        serializer = MesCuttingMarkerMasSerializer(rawData, many=True)

        return_data = serializer.data[0]

        return_data['header_sizes'] = CbrPoSizewise.objects.filter(po_id__in = po_ids, color_id = gmt_color_id).values('size_id','size__name').distinct()

        for marker in return_data['marker_list']:
            marker['cons'] = float(marker['cons'])
            marker['ley_length'] = float(marker['ley_length'])

            for size in marker['size_list'] :
                size_id = size['size_id']  
                marker['size_id' + str(size_id)] = size['qty']             
        
        pre_marker_size = len(return_data['marker_list'])   

        mc = pre_marker_size + 1;          
        
        for i in range(10 - pre_marker_size):
            
            obj = {
                "marker_name": 'M ' + str(mc),  
                "ley_length": 0,
                "cons" : 0,
                "total" : 0,
                "total_plies" : 0,
                "total_fab_required" : 0
            }

            mc += 1
            
            for size in return_data['header_sizes'] :
                size_id = size['size_id']  
                obj['size_id' + str(size_id)] = 0   

            return_data['marker_list'].append(obj)                    
    
    else :           

        return_data = {}

        return_data['id'] = ''
        
        return_data['header_sizes'] = CbrPoSizewise.objects.filter(po_id__in = po_ids, color_id= gmt_color_id).values('size_id','size__name').distinct()   

        return_data['marker_list'] = []

        for i in range(10):
            obj = {
                "marker_name": 'M ' + str(i + 1),  
                "ley_length": 0,
                "cons" : 0,
                "total" : 0,
                "total_plies" : 0,
                "total_fab_required" : 0
            }

            for size in return_data['header_sizes'] :
                size_id = size['size_id']  

                obj['size_id' + str(size_id)] = 0           

            return_data['marker_list'].append(obj)
    
    return return_data
                

def get_qty_details(po_ids,color_id):

    po_ids = list(map(int, po_ids))

    return_data = []

    ord_det = ['ORDER']
    ord_tot = ['ORDER+EXCS']
    cut_plan_qty = ['CUT PLAN']
    cut_qty = ['CUT']
    cut_bal = ['CUT BAL']

    query  = "select sum(qty) as qty, sum(qty) as cut_ord_qty from cbr_po_sizewise where po_id IN %s and color_id = %s group by size_id;"

    size_data = RawQueryService.fetch_all(query, [po_ids, color_id])
    
    ord_det.extend([size['qty'] for size in size_data])
    ord_tot.extend([size['cut_ord_qty'] for size in size_data])
    cut_plan_qty.extend([size['cut_ord_qty'] for size in size_data])
    cut_qty.extend([size['cut_ord_qty'] for size in size_data])
    cut_bal.extend(0 for size in size_data)

    return_data.append(ord_det)
    return_data.append(ord_tot)
    return_data.append(cut_plan_qty)
    return_data.append(cut_qty)
    return_data.append(cut_bal)


    
    return return_data


def get_ply_details(style_id,plan_id,fabric_id,part_id,gmt_color_id,po_ids) :     
    
    po_ids2 = list(map(int, po_ids))

    return_data = {}            
    return_data['total_plies'] = 0      
    return_data['id'] = ''  
    return_data['fabric_id'] = ''  

    return_data['header_sizes'] = CbrPoSizewise.objects.filter(po_id__in = po_ids, color_id=gmt_color_id).values('size_id','size__name').distinct()

    PlyQ = "select id from mes_cutting_ply_mas where plan_id = %s and fabric_id = %s and gmt_color_id = %s and part_id = %s;"

    plyMasData = RawQueryService.fetch_one(PlyQ, [plan_id, fabric_id,gmt_color_id,part_id])

   
    return_data['id'] = plyMasData['id'] if plyMasData else ''

    MarkerQ =  """select mk.*, ifnull(pl.ply_det_id,'') as ply_det_id, ifnull(total_plies,0) as total_plies, ifnull(eff,0) as eff, ifnull(ley_length_shrink,0) as ley_length_shrink, ifnull(ley_width_shrink,0) as ley_width_shrink, ifnull(total_fab_required,0) as total_fab_required from (select id as marker_id, marker_name, total, cons, ley_length from mes_cutting_marker_det where marker_mas_id = (select id as marker_mas_id from mes_cutting_marker_mas where style_id = %s and gmt_color_id = %s and fabric_id = %s and part_id = %s))mk left join (select id as ply_det_id, ley_length, total_plies, total_fab_required, marker_id, eff, ley_length_shrink, ley_width_shrink from mes_cutting_ply_det where ply_mas_id = %s)pl on mk.marker_id = pl.marker_id;"""


    with connection.cursor() as cursor:
        cursor.execute(MarkerQ, [style_id, gmt_color_id, fabric_id, part_id, return_data['id']])

        columns = [col[0] for col in cursor.description]
        return_data['marker_list'] = [dict(zip(columns, row)) for row in cursor.fetchall()]


        for marker in return_data['marker_list']:

            marker['total_plies'] = 0
            marker['cut_plan_qty'] = 0

            if marker['ply_det_id'] != '' :

                marker['id'] = marker['ply_det_id']
            
            return_data['fabric_id'] = fabric_id

            MinQtyMarker =  """select z.id, z.marker_qty , min(z.marker_qty) as marker_qty, sz.qty,  round(sz.qty / min(z.marker_qty),0) as no_of_plies from (select id, marker_id, size_id, qty as marker_qty from mes_cutting_marker_sizes where qty > 0 and marker_id = %s)z left join (select size_id,  sum(qty) as qty from cbr_po_sizewise where po_id IN %s and color_id = %s group by size_id)sz on z.size_id = sz.size_id;"""

            with connection.cursor() as cursor:
                cursor.execute(MinQtyMarker, [marker['marker_id'],po_ids2,gmt_color_id])
            
                columns = [col[0] for col in cursor.description]
                min_marker = [dict(zip(columns, row)) for row in cursor.fetchall()]

                marker['no_of_plies'] = min_marker[0]['no_of_plies']
                marker['total_plies'] += marker['no_of_plies']

                 
            sizeQ =  """select mk.size_id, mk.marker_qty, cut_plan_qty from (select size_id,  qty as marker_qty from mes_cutting_marker_sizes where marker_id = %s)mk left join (select size_id,  cut_plan_qty from mes_cutting_ply_sizes where ply_mas_id = %s and ply_det_id = %s)pl on mk.size_id = pl.size_id left join (select size_id, sum(qty) as qty from cbr_po_sizewise where po_id IN %s and color_id = %s group by size_id)sz on mk.size_id = sz.size_id;"""
           

            with connection.cursor() as cursor:
                cursor.execute(sizeQ, [marker['marker_id'],return_data['id'],marker['ply_det_id'],po_ids2,gmt_color_id])

                columns = [col[0] for col in cursor.description]
                marker['size_list'] = [dict(zip(columns, row)) for row in cursor.fetchall()]


                for size in marker['size_list'] :                    

                    size['cut_plan_qty'] = int(size['marker_qty']) * int(marker['no_of_plies'])
                    marker['cut_plan_qty'] += size['cut_plan_qty']
                    marker['size_id' + str(size['size_id'])] =  size['cut_plan_qty']                  

            marker['total_fab_required'] = marker['cons'] * marker['total_plies']
            marker['pre_total_fab_required'] = marker['total_fab_required']

            return_data['total_plies'] += marker['no_of_plies']

        for mk in return_data['marker_list']:
            mk['pli_perc'] = round(int(mk['total_plies']) / int(return_data['total_plies']) * 100,2)
                
    return return_data


def add_fab_req(style_id,plan_id,gmt_color_id,fabric_id,part_id,fabric_color_id, req_qty) :     

    obj = MesCuttingFabricReqMasModel.objects.filter(part_id=part_id,style_id=style_id,plan_id=plan_id,gmt_color_id=gmt_color_id,
    fabric_id=fabric_id,fabric_color_id=fabric_color_id).first()
   
    if obj:

        obj.req_qty = float(obj.req_qty) + float(req_qty)
        obj.save(update_fields=['req_qty'])

    else:
        MesCuttingFabricReqMasModel.objects.create( part_id=part_id,style_id_id=style_id,plan_id_id=plan_id,gmt_color_id_id=gmt_color_id,fabric_id_id=fabric_id,fabric_color_id_id=fabric_color_id,req_qty=req_qty)



def get_header_sizes(po_ids, gmt_color_id):

    po_ids_list =  list(map(int, po_ids.split(',')))

    sizes =  list(CbrPoSizewise.objects.filter(po_id__in = po_ids_list, color_id = gmt_color_id).values('size_id','size__name').distinct())

    total = {}
    total['size_name'] = "Total"
    sizes.append({'size_id' : 'null' , 'size__name' : 'TOTAL'})

    return list(sizes)