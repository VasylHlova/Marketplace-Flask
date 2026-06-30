from datetime import UTC, datetime, timedelta

from app.core.celery import celery_app
from app.core.config import settings
from app.db.database import db
from app.repositories.base.protocols import MediaRepositoryProtocol
from app.repositories.media import SqlMediaRepository
from app.storages.client import MinioStorageClient
from app.storages.protocols import StorageClientProtocol

def _cleanup_orphaned_media(storage: StorageClientProtocol, repo: MediaRepositoryProtocol):
    active_urls = repo.get_active_urls()
    base_prefix = f"{settings.MINIO_PUBLIC_URL}/{settings.MINIO_BUCKET_NAME}/"
    active_keys = {url.replace(base_prefix, "") for url in active_urls}
    cutoff_time = datetime.now(UTC) - timedelta(hours=24)

    for obj in storage.list_objects():
        obj_key = obj["Key"]
        last_modified = obj["LastModified"]
        if obj_key not in active_keys and last_modified < cutoff_time:
            storage.delete(obj_key)


def _run_cleanup_orphaned_media_task():
    storage = MinioStorageClient(
        bucket=settings.MINIO_BUCKET_NAME,
        url=settings.MINIO_URL,
        user=settings.MINIO_ROOT_USER,
        password=settings.MINIO_ROOT_PASSWORD,
    )
    from app.main import create_app
    flask_app = create_app()
    with flask_app.app_context():
        repo = SqlMediaRepository(db.session)
        _cleanup_orphaned_media(storage, repo)


@celery_app.task(bind=True, max_retries=3)
def cleanup_orphaned_media_task(self):
    try:
        _run_cleanup_orphaned_media_task()
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)
