from fetcher import fetch_all_repos
from transformer import process_all_repos
from storage import save_all_data
from logger import get_logger

logger = get_logger(__name__)

def run_pipeline():
    logger.info("Pipeline starting")
    fetched_data = fetch_all_repos()
    repos, contributors, commit_activity = process_all_repos
    save_all_data(repos, contributors, commit_activity)
    logger.info("Pipeline complete")

if __name__ == '__main__':
    run_pipeline()

