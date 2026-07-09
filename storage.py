import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker 
from models import Base, Repo, Contributor, CommitActivity 
from logger import get_logger
logger = get_logger(__name__)

def get_session():
    load_dotenv()
    db_user = os.getenv('DB_USER')
    db_password = os.getenv('DB_PASSWORD')
    db_host = os.getenv('DB_HOST')
    db_port = os.getenv('DB_PORT')
    db_name = os.getenv('DB_NAME')
    connection_string = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    engine = create_engine(connection_string)
    Base.metadata.create_all(engine)
    SessionFactory = sessionmaker(bind=engine)
    return SessionFactory() 
def save_all_data(clean_repos: list[dict], clean_contributors: list[dict], clean_commit_activity: list[dict]) -> None:
    session = get_session()
    try:
        for repo_dict in clean_repos:
            repo_row = Repo(**repo_dict)
            session.merge(repo_row)
        for contributor_dict in clean_contributors:

            contributor_row = Contributor(**contributor_dict)
            session.add(contributor_row)
        for week_dict in clean_commit_activity:
            week_row = CommitActivity(**week_dict)
            session.add(week_row)

        session.commit()
        logger.info(
            f"Saved {len(clean_repos)} repos,"
            f"{len(clean_contributors)} contributors"
            f"{len(clean_commit_activity)} commit-activity weeks"
        )
    except Exception as e:
        session.rollback()
        logger.error(f"Storage failed, rolling back entire transcation:{e}")
        raise 
    finally:
        session.close()


