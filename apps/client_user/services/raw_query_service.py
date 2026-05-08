from django.db import connection

class RawQueryService:

    @staticmethod
    def fetch_all(query, params=None):
        with connection.cursor() as cursor:
            cursor.execute(query, params or [])
            columns = [col[0] for col in cursor.description]
            return [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

    @staticmethod
    def fetch_one(query, params=None):
        with connection.cursor() as cursor:
            cursor.execute(query, params or [])
            columns = [col[0] for col in cursor.description]
            row = cursor.fetchone()
            return dict(zip(columns, row)) if row else None

    @staticmethod
    def execute(query, params=None):
        with connection.cursor() as cursor:
            cursor.execute(query, params or [])