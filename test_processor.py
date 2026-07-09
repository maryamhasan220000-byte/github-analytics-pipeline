from datetime import datetime, timezone 
from transformer import parse_github_date, transform_repo_info

def test_parse_valid_date():
    result = parse_github_date('2008-01-17T23:11:05Z', 'test')
    assert result.year == 2008
    assert result.month ==1 
    assert result.day ==17

def test_parse_none_date():
    result = parse_github_date(None, 'test')
    assert result is None 

def test_parse_invalid_date():
    result = parse_github_date('not_real_dar=te', 'test')
    assert result is None 