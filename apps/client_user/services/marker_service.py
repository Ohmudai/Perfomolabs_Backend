
from apps.client_user.models.fabric.mes_cutting_marker_mas import MesCuttingMarkerMas
from apps.client_user.serializers.fabric.mes_cutting_marker_mas_serializer import MesCuttingMarkerMasSerializer
from apps.client_user.models.fabric.cbr_po_sizewise import CbrPoSizewise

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
                "ley_length": 1.5,
                "cons" : 0,
                "total" : 0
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
                "ley_length": 1.5,
                "cons" : 0,
                "total" : 0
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
