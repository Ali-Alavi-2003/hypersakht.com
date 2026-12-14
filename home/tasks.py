from celery import shared_task
from services.bucket import bucket


def get_all_bucket_objects():
    return bucket.get_objects()


@shared_task
def delete_object_task(key):
    return bucket.delete_object(key)