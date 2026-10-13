import arxiv


def fetch_arxiv_papers(query, max_results=10):

    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate
    )

    papers = []

    client = arxiv.Client()

    for result in client.results(search):

        papers.append({
            "title": result.title,
            "authors": [
                author.name
                for author in result.authors
            ],
            "summary": result.summary,
            "url": result.entry_id
        })

    return papers