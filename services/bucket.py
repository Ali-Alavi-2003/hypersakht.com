import boto3
from django.conf import settings


class Bucket:

    def __init__(self):
        self._conn = None

    @property
    def conn(self):

        if self._conn is None:
            session = boto3.session.Session()

            self._conn = session.client(
                service_name=settings.AWS_SERVICE_NAME,
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                endpoint_url=settings.AWS_S3_ENDPOINT_URL,
            )

        return self._conn

    def get_objects(self):

        paginator = self.conn.get_paginator('list_objects_v2')

        objects = []

        for page in paginator.paginate(
            Bucket=settings.AWS_STORAGE_BUCKET_NAME
        ):
            objects.extend(page.get('Contents', []))

        return objects

    def delete_object(self, key):

        self.conn.delete_object(
            Bucket=settings.AWS_STORAGE_BUCKET_NAME,
            Key=key
        )

        return True

    def get_object_stream(self, key):

        return self.conn.get_object(
            Bucket=settings.AWS_STORAGE_BUCKET_NAME,
            Key=key
        )


bucket = Bucket()