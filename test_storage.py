from datetime import datetime, timezone
from storage import save_all_data

fake_repo = {
    'repo_id': 999999,
    'label': 'TestRepo',
    
   
    'stars': 100,
    'forks': 20,
    'open_issues': 5,
  
    'created_at': datetime(2020, 1, 1, tzinfo=timezone.utc),
    'fetched_at': datetime.now(timezone.utc)
}

fake_contributors = [
    {'repo_id': 999999, 'username': 'fake_user_1', 'contributions': 50},
    {'repo_id': 999999, 'username': 'fake_user_2', 'contributions': 30},
]

fake_commit_activity = [
    {'repo_id': 999999, 'week_number': 1, 'commit_count': 5},
    {'repo_id': 999999, 'week_number': 2, 'commit_count': 12},
]

save_all_data([fake_repo], fake_contributors, fake_commit_activity)

print("Test complete. Check pgAdmin for linked rows.")