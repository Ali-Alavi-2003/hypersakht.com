from services.bucket import bucket



def get_all_bucket_objects():
    result = bucket.get_objects()
    return result