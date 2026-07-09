from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base

Base = declarative_base()
class Repo(Base):
    __tablename__ ='repos'
    repo_id = Column(Integer, primary_key=True)
    label = Column(String, nullable=False)
    stars= Column(Integer, nullable=True)
    forks = Column(Integer, nullable=True)
    open_issues= Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=True)
    fetched_at= Column(DateTime(timezone=True), nullable=False)

class Contributor(Base):
    __tablename__ ='contributors'
    id = Column(Integer,primary_key=True, autoincrement=True)
    repo_id = Column(Integer, ForeignKey('repos.repo_id'), nullable=False)
    username = Column(String, nullable=False)
    contributions = Column(Integer, nullable=False)

class CommitActivity(Base):
    __tablename__ ='commit_activity'
    id = Column(Integer, primary_key=True, autoincrement=True)
    repo_id = Column(Integer, ForeignKey('repos.repo_id'), nullable=False)
    week_number = Column(Integer, nullable=False)
    commit_count = Column(Integer, nullable=False)
    