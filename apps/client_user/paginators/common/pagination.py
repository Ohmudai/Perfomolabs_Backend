from rest_framework.pagination import PageNumberPagination
from django.http import JsonResponse


class MasterPagination(PageNumberPagination):
    page_size = 10                          
    page_size_query_param = 'page_size'     
    max_page_size = 100                     

    def get_paginated_response(self, data, message='Data fetched successfully'):
        """
        Custom paginated response matching the existing frontend response structure.
        """
        return JsonResponse({
            'result': data,
            'status': True,
            'message': message,
            'toast': 'false',
            'type': 'success',
            'totalRecords': self.page.paginator.count,
            'totalPages': self.page.paginator.num_pages
        }, status=200)
