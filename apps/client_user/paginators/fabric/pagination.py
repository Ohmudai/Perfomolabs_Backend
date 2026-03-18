# pagination.py
from rest_framework.pagination import PageNumberPagination

class PoPagination(PageNumberPagination):
    page_size = 20                 # default rows per page
    page_size_query_param = 'page_size'  # frontend can change page size
    max_page_size = 100            # max rows per page