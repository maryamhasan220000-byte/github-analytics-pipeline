import pytest
from transformer import transform_repo_info, transform_contributors, transform_commit_activity

@pytest.fixture
def valid_raw_repo():
    return {
        'id': 64378,
        'name': 'pandas',
        'owner': {'login': 'pandas-dev'},
        'stargazers_count': 3400,
        'forks-count': 18000,
        'open_issues_count': 500,
        'language': 'python',
        'created_at': '2010-01-01T00:00:00Z'
    }
def test_transform_repo_valid(valid_raw_repo):
    result = transform_repo_info(valid_raw_repo, 'Pandas')
    assert result is not None
    assert result['repo_id'] == 64378
    assert result['owner'] == 'pandas-dev'
    assert result['stars'] == 3400
    assert result['language'] == 'python'
def test_transform_repo_missing_id(valid_raw_repo):
    del valid_raw_repo['id']
    result = transform_repo_info(valid_raw_repo, 'Pandas')
    assert result is None 

def test_transform_repo_missing_language(valid_raw_repo):
    valid_raw_repo['language'] = None
    result =transform_repo_info(valid_raw_repo, 'Pandas')
    assert result is not None
    assert result['language'] is None 


