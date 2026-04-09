
from apps.client_user.models.fabric.mes_cutting_marker_mas import MesCuttingMarkerMas
from apps.client_user.serializers.fabric.mes_cutting_marker_mas_serializer import MesCuttingMarkerMasSerializer
from apps.client_user.models.fabric.cbr_po_sizewise import CbrPoSizewise
from apps.client_user.models.fabric.mes_cutting_fabric_req_mas import MesCuttingFabricReqMasModel

from django.db import connection

def get_marker_data(po_ids,style_id,color_id,fabric_id):

    rawData = MesCuttingMarkerMas.objects.filter( style_id = style_id, color_id = color_id,fabric_id = fabric_id)        
    
    if rawData :

        serializer = MesCuttingMarkerMasSerializer(rawData, many=True)

        return_data = serializer.data[0]

        return_data['header_sizes'] = CbrPoSizewise.objects.filter(po_id__in = po_ids, color_id=color_id).values('size_id','size__name').distinct()

        for marker in return_data['marker_list']:

            for size in marker['size_list'] :
                size_id = size['size_id']  
                marker['size_id' + str(size_id)] = size['qty']             
        
        pre_marker_size = len(return_data['marker_list'])             
        
        for i in range(10 - pre_marker_size):
            
            obj = {
                "marker_name": 'M ' + str(i),  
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
    
    else :           

        return_data = {}

        return_data['id'] = ''
        
        return_data['header_sizes'] = CbrPoSizewise.objects.filter(po_id__in = po_ids, color_id=color_id).values('size_id','size__name').distinct()   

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

    return_data = []

    ord_det = ['ORDER']
    ord_tot = ['ORDER+EXCS']
    cut_plan_qty = ['CUT PLAN']
    cut_qty = ['CUT']
    cut_bal = ['CUT BAL']

    size_data = CbrPoSizewise.objects.filter(po_id__in = po_ids, color_id=color_id).values('size_id','size__name','qty','cut_ord_qty').distinct() 
    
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


def get_ply_details(style_id,po_ids,po_ids2, color_id) :     

    return_data = {}            
    return_data['total_plies'] = 0      
    return_data['id'] = ''  
    return_data['fabric_id'] = ''  

    return_data['header_sizes'] = CbrPoSizewise.objects.filter(po_id__in = po_ids, color_id=color_id).values('size_id','size__name')

    MarkerQ =  """select * from (select id as marker_mas_id, fabric_id from mes_cutting_marker_mas where style_id = %s and color_id = %s and fabric_id = %s)x left join (select id as marker_id, marker_mas_id, marker_name, total, cons, ley_length, total_plies, total_fab_required from mes_cutting_marker_det)y on x.marker_mas_id = y.marker_mas_id"""


    with connection.cursor() as cursor:
        cursor.execute(MarkerQ, [style_id, color_id, 1])

        columns = [col[0] for col in cursor.description]
        return_data['marker_list'] = [dict(zip(columns, row)) for row in cursor.fetchall()]


        for marker in return_data['marker_list']:

            marker['total_plies'] = 0
            marker['cut_plan_qty'] = 0

            marker['id'] = marker['marker_id']
            
            return_data['id'] = marker['marker_mas_id']
            return_data['fabric_id'] = marker['fabric_id']

            MinQtyMarker =  """select z.id, z.marker_qty , min(z.marker_qty) as marker_qty, sz.qty,  round(sz.qty / min(z.marker_qty),0) as no_of_plies from (select id, marker_id, size_id, qty as marker_qty from mes_cutting_marker_sizes where qty > 0 and marker_id = %s)z left join (select size_id, qty from cbr_po_sizewise where po_id in(%s) and color_id = %s)sz on z.size_id = sz.size_id;"""

            with connection.cursor() as cursor:
                cursor.execute(MinQtyMarker, [marker['marker_id'],po_ids2,color_id])
            
                columns = [col[0] for col in cursor.description]
                min_marker = [dict(zip(columns, row)) for row in cursor.fetchall()]

                marker['no_of_plies'] = min_marker[0]['no_of_plies']
                marker['total_plies'] += marker['no_of_plies']
            
            sizeQ =  """select * from (select id, marker_id, size_id, qty as marker_qty from mes_cutting_marker_sizes where marker_id = %s)z left join (select size_id, qty from cbr_po_sizewise where po_id in(%s) and color_id = %s)sz on z.size_id = sz.size_id;"""

            with connection.cursor() as cursor:
                cursor.execute(sizeQ, [marker['marker_id'],po_ids2,color_id])
            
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


def add_fab_req(style_id,plan_id,gmt_color_id,fabric_id,fabric_color_id, req_qty) :     

    obj = MesCuttingFabricReqMasModel.objects.filter(style_id=style_id,plan_id=plan_id,gmt_color_id=gmt_color_id,
    fabric_id=fabric_id,fabric_color_id=fabric_color_id).first()
   
    if obj:

        obj.req_qty = float(obj.req_qty) + float(req_qty)
        obj.save(update_fields=['req_qty'])

    else:
        MesCuttingFabricReqMasModel.objects.create( style_id=style_id,plan_id=plan_id,gmt_color_id=gmt_color_id,fabric_id=fabric_id,fabric_color_id=fabric_color_id,req_qty=req_qty)
