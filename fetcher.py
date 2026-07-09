import requests 
import json
import time 
from datetime import datetime 

with open('config.json', 'r') as f:
    config = json.load(f)

"""
    Central function for ALL GitHub API requests.
    Every single API call in this project goes through here.
    
    Handles:
    - Adding required headers to every request
    - Tracking request count for rate limiting
    - Slowing down when approaching rate limit
    - Consistent error handling across all endpoints
    
    Receives:
    - url: string — the full GitHub API URL to call
    
    Returns:
    - response object if successful
    - None if anything goes wrong
    
    Interview point: centralising all requests in one function
    means rate limiting, headers, and error handling are written
    once and applied everywhere automatically.
    """
def make_request(url):
   
    headers = {
        'User-Agent': config['api']['user_agent'],
        'Accept': 'application/vnd.github.v3+json'
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 403:
            print(f"[ERROR] 403 Forbidden. Rate limit or missing user-agent.")
        if response.status_code == 404:
            print(f"[ERROR] 404 Not Found. Check repo owner/name in config")
        if response.status_code != 200:
            print(f"[ERROR] Unexpected status {response.status_code} for {url}")
            return None 
        remaining = int(response.headers['X-RateLimit-Remaining'])
        if remaining < 5:
            reset_time = int(response.headers['X-RateLimit-Reset'])
            sleep_seconds= reset_time - time.time()
            print(f" [RATE LIMIT]Only {remaining} requests left. sleeping {sleep_seconds:0f} seconds...")
            time.sleep(sleep_seconds)
        return response 
    except requests.exceptions.ConnectionError:
        print(f"  [ERROR] No internet connection")
        return None
    except requests.exceptions.Timeout:
        print(f"  [ERROR] request timed out: {url}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"   [ERROR] Unexpected error : {str(e)}")
        return None
def fetch_repo_info(owner, repo):
    base_url = config['api']['base_url']
    url =f"{base_url}/repos/{owner}/{repo}"
    print(f"   [FETCH] Repo info: {owner}/{repo}")
    response = make_request(url)
    if response is None:
        return None 
    return response.json()
def fetch_contributors(owner, repo):
    base_url =config['api']['base_url']
    per_page = config['api']['contributors_per_repo']
    all_contributors =[]
    page =1
    while True:
        url =f"{base_url}/repos/{owner}/{repo}/contributors?per_page={per_page}&page={page}"
        reponse= make_request(url)
        if reponse is None:
            break
        contributors= reponse.json()
        if not isinstance(contributors, list):
            break
        if not contributors:
            break
        all_contributors.extend(contributors)
        print(f"  [PAGE{page}]Got {len(contributors)} contributors")
        if len(contributors) < per_page:
            break
        page+=1
    return all_contributors
def fetch_commit_activity(owner, repo):
    base_url = config['api']['base_url']
    url= f"{base_url}/repos/{owner}/{repo}/stats/commit_activity"
    print(f" [FETCH] Commit activity:{owner}/{repo}")
    for attempt in range(3):
        response = make_request(url)
        if response is None:
            return[]
        if response.status_code==202:
            print(f" [WAITING] Github computing stats. Retrying in 3 seconds...")
            time.sleep(3)
            continue 
        data= response.json()
        if not isinstance(data, list):
            return[]
        weekly_commits= [week['total'] for week in data]
        return weekly_commits
    print(f"  [WARNING] Could not get commit activity in 3 attempts ")
    return []

def fetch_all_repos():
    repositiories= config['repositories']
    results=[]
    failed=[]
    print(f"\n Fetching data for {len(repositiories)}repositiories...\n")
    for repo_config in repositiories:
        owner = repo_config['owner']
        repo = repo_config['repo']
        label = repo_config['label']
        repo_info = fetch_repo_info(owner, repo)
        if repo_info is None:
            print(f"[SKIP] Could not fetch {label}. Moving to the next repo\n")
            failed.append(label)
            continue 
        contributors = fetch_contributors(owner, repo)
        commit_activity= fetch_commit_activity(owner, repo)
        combined={
            'label': label,
            'owner': owner,
            'repo': repo,
            'raw_repo': repo_info,
            'raw_contributors': contributors,
            'raw_comit_activity': commit_activity
            
        }
        results.append(combined)
        print(f"   [DONE] {label} fetched successfully.\n")
        time.sleep(1)
    print(f" Sccessfully fecthed: {len(results)} repos")
    if failed:
        print(f" Failed repos: {failed}")
    return results


        
          
          


    