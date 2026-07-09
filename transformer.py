from datetime import datetime, timezone
from logger import get_logger 

logger = get_logger(__name__)

def transform_repo_info(raw_repo: dict, label: str) -> dict | None:
    repo_id = raw_repo.get('id')
    repo_name = raw_repo.get('name')
    owner_login = raw_repo.get('owner', {}).get('login')
    if repo_id is None or repo_name is None or owner_login is None:
        logger.error(
            f"Repo'{label}' missing critical fields."
            f"id={repo_id}, name={repo_name}, owner={owner_login}, Skipping"
        )
        return None 
    stars = raw_repo.get('stargazers_count')
    forks = raw_repo.get('forks_count')
    open_issues = raw_repo.get('open_issues_count')
    language = raw_repo.get('language')

    if stars is None:
        logger.warning(f"repo{label} is missing stargazers_count. Defaulting it to none")
    if forks is None:
        logger.warning(f"repo{label} is missing forks_count. Defaulting it to none")
    if open_issues is None:
        logger.warning(f"repo{label} is missing open_issues_count. Deafulting it to none")
    if language is None:
        logger.warning(f"repo{label} cant detect language. Defaulting it to none")

    created_at_raw = raw_repo.get('created_at')
    created_at =parse_github_date(created_at_raw, label)

    clean_repo ={
        'repo_id': repo_id,
         'label' : label,
         'owner' : owner_login,
         'repo_name': repo_name,
         'stars': stars,
         'forks': forks,
         'open_issues': open_issues,
         'language': language,
         'created_at': created_at,
         'fetched_at': datetime.now(timezone.utc)

    }
    return clean_repo
def parse_github_date(date_string: str | None, label: str) -> datetime | None:
    if date_string is None:
        return None
    try: 
        clean_date = date_string.replace('Z', '+00:00')
        parsed = datetime.fromisoformat(clean_date)
        return parsed 
    except ValueError:
        logger.error(f" Repo {label} has unparseable date:{date_string} ")
        return None
    
def transform_contributors(raw_contributors: list, repo_id: int, label:str)->list[dict]:
    clean_contributors=[]
    for contributor in raw_contributors:
        username = contributor.get('login')
        contributions = contributor.get('contributors')
        if username is None:
            logger.warning(
                f"Repo {label} is missing username. Skipping this entry" )
            continue 
        if contributions is None:
            logger.warning(
                f"Repo{label} has no contribution count."
                f" Defaulting to 0"
            )
            contributions = 0
##For a contributor's contributions count specifically — if GitHub includes someone in the contributors list at all, it's because they reliably know exactly how many contributions that person made; this field being absent here would be extremely unusual and likely indicates something different is going on, not a meaningful "unknown count." In this specific case, defaulting to 0 is a defensible practical choice mainly so the rest of your code — sums, averages, sorting by contribution count — doesn't have to handle None values scattered throughout this particular column.
#Honestly — is this a clear-cut, obvious decision, or a judgment call?
#This one is genuinely more of a judgment call than the stars decision. If you wanted to be maximally rigorous and consistent with our earlier principle, you could argue this should ALSO default to None rather than 0, for exactly the same reasoning. Either choice is defensible. I'm choosing 0 here mainly for practical downstream convenience, but flagging honestly that reasonable engineers could disagree on this specific case — and being able to articulate that tradeoff yourself in an interview is more valuable than pretending there's only one right answer.
        clean_contributor ={
            'repo_id': repo_id,
            'username':username,
            'contributions':contributions
        }
        clean_contributors.append(clean_contributor)
    logger.info(f"Repo{label}: transformed{len(clean_contributors)} contributors")
    return clean_contributors
def transform_commit_activity(raw_commit_data: list[int], repo_id: int, label:str) ->list[dict]:
    if not raw_commit_data:
        logger.warning(f"Repo{label} has no commit activity")
        return []
    clean_weeks =[]
    for week_index , commit_count in enumerate(raw_commit_data, start=1):
        if commit_count is None:
            logger.warning(
                f"Repo{label}, week{week_index} has no commit count. Defaulting it to 0"
            )
            commit_count=0
        clean_week ={
            'repo_id':repo_id,
            'commit_count': commit_count,
            'week_number': week_index
        }
        clean_weeks.append(clean_week)
    logger.info(f"Repo{label}: transformed {len(clean_weeks)} weeks of commit activity")
    return clean_weeks
def process_all_repos(fetched_data: list[dict])->tuple[list[dict], list[dict], list[dict]]:
    all_repos=[]
    all_contributors=[]
    all_commit_activity=[]
    logger.info(f"Starting transformation for {len(fetched_data)} repos")
    for repo_data in fetched_data:
        label = repo_data.get('label')
        raw_repo = repo_data.get('raw_repo')
        raw_contributors= repo_data.get('raw_contributors', [])
        raw_commit_activity = repo_data.get('raw_commit_activity', [])
        if raw_repo is None:
            logger.error(f"Repo{label} has no raw repo data. Skipping entirely")
            continue
        clean_repo = transform_repo_info(raw_repo, label)
        if clean_repo is None:
            logger.error(f"Repo{label} failed identity validation. Skipping entirely")
            continue
        repo_id =clean_repo['repo_id']
        clean_contributors = transform_contributors(raw_contributors, repo_id, label)
        clean_weeks = transform_commit_activity(raw_commit_activity, repo_id, label)
        all_repos.append(clean_repo)
        all_contributors.extend(clean_contributors)
        all_commit_activity.extend(clean_weeks)
    logger.info(
        f" Transformation complete."
        f"{len(all_repos)} repos,"
        f"{len(all_contributors)} contributors,"
        f"{len(all_commit_activity)} commit-activity weeks"
    )
    return all_repos, all_contributors, all_commit_activity






        

    
        

    

    