"""GraphQL queries — from proposal.graphql / submit.graphql / poll.graphql"""
import pathlib

def _load(name, fallback):
    p = pathlib.Path(name)
    return p.read_text().strip() if p.exists() else fallback

PROPOSAL_QUERY = _load("proposal.graphql", "")
SUBMIT_QUERY   = _load("submit.graphql", "")
POLL_QUERY     = _load("poll.graphql", "")

if not PROPOSAL_QUERY:
    raise RuntimeError("proposal.graphql missing — put it in /opt/pussycat-heroku/")
