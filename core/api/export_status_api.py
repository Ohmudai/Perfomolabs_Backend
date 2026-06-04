from rest_framework.decorators import api_view
from rest_framework.response import Response
from core.models import ExportJob


@api_view(['GET'])
def export_status(request, job_id):
    try:
        job = ExportJob.objects.get(id=job_id)

        return Response({
            "job_id": job.id,
            "status": job.status,
            "file_url": job.file_path
        })

    except ExportJob.DoesNotExist:
        return Response(
            {"status": "NOT_FOUND"},
            status=404
        )