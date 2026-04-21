from django.db import connection, transaction
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q

from rest_framework.views import APIView
from rest_framework.response import Response

from apps.client_user.models.fabric.fab_issue import FabIssueMas, FabIssueChild,MesLayEntry
import json

# =====================================================
# 1. REQUEST DROPDOWN API
# =====================================================
class GetReqNoSB(APIView):

    def get(self, request):
        search = request.GET.get('search', '')

        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    id AS value,
                    id AS name
                FROM mes_cutting_fabric_req_mas
                WHERE id LIKE %s
                ORDER BY id DESC
                LIMIT 50
            """, [f"%{search}%"])

            columns = [col[0] for col in cursor.description]
            data = [dict(zip(columns, row)) for row in cursor.fetchall()]

        return JsonResponse(data, safe=False)


# =====================================================
# 2. REQUEST DETAILS (ROLL LIST FETCH)
# =====================================================
class get_request_details(APIView):

    def get(self, request, req_id):

        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    req.id AS req_id,
                    req.request_date,
                    req.request_to,
                    req.request_from,
                    req.request_person,
                    req.req_qty,

                    grn.id AS grn_id,
                    grn.lot_no,

                    det.id AS roll_id,
                    det.roll_no,
                    det.roll_wt,

                    rack.rack_id

                FROM mes_cutting_fabric_req_mas req

                LEFT JOIN mes_fab_grn_mas grn 
                    ON grn.style_no = req.style_id
                    AND grn.fab_name = req.fabric_id
                    AND grn.fab_color = req.fabric_color_id

                LEFT JOIN mes_fab_grn_det det 
                    ON det.fab_grn_id = grn.id

                LEFT JOIN mes_rack_allocation rack 
                    ON rack.roll_id = det.id

                WHERE req.id = %s
            """, [req_id])

            columns = [col[0] for col in cursor.description]
            rows = [dict(zip(columns, row)) for row in cursor.fetchall()]

        if not rows:
            return JsonResponse({"message": "No data found"}, status=404)

        response = {
            "req_id": rows[0]["req_id"],
            "request_date": rows[0]["request_date"],
            "request_to": rows[0]["request_to"],
            "request_from": rows[0]["request_from"],
            "request_person": rows[0]["request_person"],
            "req_qty": rows[0]["req_qty"],
            "roll_list": []
        }

        for row in rows:
            if row["roll_id"]:
                response["roll_list"].append({
                    "roll_id": row["roll_id"],
                    "lot_no": row["lot_no"],
                    "roll_no": row["roll_no"],
                    "roll_wt": float(row["roll_wt"]),
                    "rack_id": row["rack_id"],
                    "selected": False
                })

        return JsonResponse(response, safe=False)


# =====================================================
# 3. SAVE API
# =====================================================
class FabIssueSave(APIView):

    def post(self, request):
        try:
            data = request.data

            req_id = data.get('req_id')
            roll_list = data.get('roll_list', [])
            created_by = request.user.id if request.user.is_authenticated else 1

            total_issue = 0

            last_id = FabIssueMas.objects.count() + 1
            issue_no = f"ISSUE-{last_id}"

            with transaction.atomic():

                mas = FabIssueMas.objects.create(
                    issue_no=issue_no,
                    req_id=req_id,
                    total_issue=0,
                    created_by=created_by
                )

                child_objs = []

                for roll in roll_list:
                    if not roll.get('selected'):
                        continue

                    wt = float(roll.get('roll_wt', 0))
                    total_issue += wt

                    child_objs.append(
                        FabIssueChild(
                            fab_issue_mas=mas,
                            roll_id=roll.get('roll_id'),
                            rack_id=roll.get('rack_id'),
                            fabric_id=roll.get('fabric_id'),
                            color_id=roll.get('color_id'),
                            roll_no=roll.get('roll_no'),
                            roll_wt=wt,
                            created_by=created_by
                        )
                    )

                FabIssueChild.objects.bulk_create(child_objs)

                mas.total_issue = total_issue
                mas.save()

            return Response({
                "status": True,
                "message": "Saved successfully",
                "issue_id": mas.id,
                "issue_no": mas.issue_no
            })

        except Exception as e:
            return Response({
                "status": False,
                "message": str(e)
            })


# =====================================================
# 4. LIST API
# =====================================================
class FabIssueList(APIView):

    def get(self, request):
        try:
            data = []

            masters = FabIssueMas.objects.all().order_by('-id')

            for mas in masters:
                rolls = FabIssueChild.objects.filter(fab_issue_mas=mas)

                roll_list = []
                for r in rolls:
                    roll_list.append({
                        "id": r.id,
                        "roll_id": r.roll_id,
                        "rack_id": r.rack_id,
                        "fabric_id": r.fabric_id,
                        "color_id": r.color_id,
                        "roll_no": r.roll_no,
                        "roll_wt": r.roll_wt
                    })

                data.append({
                    "id": mas.id,
                    "issue_no": mas.issue_no,
                    "req_id": mas.req_id,
                    "total_issue": mas.total_issue,
                    "roll_list": roll_list
                })

            return Response({
                "status": True,
                "data": data
            })

        except Exception as e:
            return Response({
                "status": False,
                "message": str(e)
            })


# =====================================================
# 5. UPDATE API
# =====================================================
class FabIssueUpdate(APIView):

    def post(self, request):
        try:
            data = request.data

            issue_id = data.get('id')
            roll_list = data.get('roll_list', [])
            updated_by = request.user.id if request.user.is_authenticated else 1

            mas = FabIssueMas.objects.get(id=issue_id)

            total_issue = 0

            with transaction.atomic():

                FabIssueChild.objects.filter(fab_issue_mas=mas).delete()

                new_children = []

                for roll in roll_list:
                    if not roll.get('selected'):
                        continue

                    wt = float(roll.get('roll_wt', 0))
                    total_issue += wt

                    new_children.append(
                        FabIssueChild(
                            fab_issue_mas=mas,
                            roll_id=roll.get('roll_id'),
                            rack_id=roll.get('rack_id'),
                            fabric_id=roll.get('fabric_id'),
                            color_id=roll.get('color_id'),
                            roll_no=roll.get('roll_no'),
                            roll_wt=wt,
                            created_by=updated_by
                        )
                    )

                FabIssueChild.objects.bulk_create(new_children)

                mas.total_issue = total_issue
                mas.updated_by = updated_by
                mas.updated_at = timezone.now()
                mas.save()

            return Response({
                "status": True,
                "message": "Updated successfully"
            })

        except FabIssueMas.DoesNotExist:
            return Response({
                "status": False,
                "message": "Record not found"
            })

        except Exception as e:
            return Response({
                "status": False,
                "message": str(e)
            })


class SaveLayEntry(APIView):

    def post(self, request):

        try:
            data = json.loads(request.data.get('value', '{}'))

            qr_id = data.get('qr_id')
            rolls = data.get('rolls', [])
            user_id = request.user.id if request.user.is_authenticated else None

            for r in rolls:

                obj, created = MesLayEntry.objects.update_or_create(
                    qr_id=1,
                    roll_no=r.get('roll_no'),
                    defaults={
                        'no_of_ply': r.get('no_of_ply'),
                        'used_end_bit': r.get('used_end_bit'),
                        'unused_end_bit': r.get('unused_end_bit'),
                        'updated_by': user_id,
                        'updated_at': timezone.now()
                    }
                )

                if created:
                    obj.created_by = user_id
                    obj.created_at = timezone.now()
                    obj.save()

            return Response({
                'type': 'success',
                'message': 'Saved successfully'
            })

        except Exception as e:
            return Response({
                'type': 'error',
                'message': str(e)
            })