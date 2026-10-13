def calculate_trends_score(
    github_repos,
    papers
):

    github_score = min(
        len(github_repos) * 5,
        50
    )

    paper_score = min(
        len(papers) * 5,
        50
    )

    return github_score + paper_score