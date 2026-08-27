from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.api.deps import require_admin
from app.services.scrapers import SCRAPERS
from app.tasks.queue import get_queue
from app.tasks.refresh_prices import refresh_prices_for_store

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


class ScrapeJobEnqueued(BaseModel):
    job_id: str
    store: str


@router.post(
    "/scrape/{store}", response_model=ScrapeJobEnqueued, status_code=status.HTTP_202_ACCEPTED
)
def trigger_scrape(store: str) -> ScrapeJobEnqueued:
    if store not in SCRAPERS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No scraper registered for store '{store}'. Available: {list(SCRAPERS)}",
        )
    job = get_queue().enqueue(refresh_prices_for_store, store)
    return ScrapeJobEnqueued(job_id=job.id, store=store)
