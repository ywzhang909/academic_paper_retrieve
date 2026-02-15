"""Paper Acquisition Skills - RSS Feed Presets.

This module provides preset RSS feed configurations for popular academic journals.
Based on publicly available RSS feeds from major publishers.
"""

from __future__ import annotations

# Preset RSS feed configurations
# Format: category -> list of feeds with name, url, venue, description

RSS_PRESETS: list[dict] = [
    # ============================================================
    # Computer Science - arXiv
    # ============================================================
    {
        "category": "Computer Science - arXiv",
        "feeds": [
            {
                "name": "arXiv - Machine Learning (cs.LG)",
                "url": "https://rss.arxiv.org/rss/cs.LG",
                "venue": "arXiv",
                "feed_type": "arxiv",
                "description": "Machine Learning papers from arXiv",
            },
            {
                "name": "arXiv - Artificial Intelligence (cs.AI)",
                "url": "https://rss.arxiv.org/rss/cs.AI",
                "venue": "arXiv",
                "feed_type": "arxiv",
                "description": "Artificial Intelligence papers from arXiv",
            },
            {
                "name": "arXiv - Computation and Language (cs.CL)",
                "url": "https://rss.arxiv.org/rss/cs.CL",
                "venue": "arXiv",
                "feed_type": "arxiv",
                "description": "Computation and Language (NLP) papers from arXiv",
            },
            {
                "name": "arXiv - Computer Vision (cs.CV)",
                "url": "https://rss.arxiv.org/rss/cs.CV",
                "venue": "arXiv",
                "feed_type": "arxiv",
                "description": "Computer Vision papers from arXiv",
            },
            {
                "name": "arXiv - Robotics (cs.RO)",
                "url": "https://rss.arxiv.org/rss/cs.RO",
                "venue": "arXiv",
                "feed_type": "arxiv",
                "description": "Robotics papers from arXiv",
            },
            {
                "name": "arXiv - Neural and Evolutionary Computing (cs.NE)",
                "url": "https://rss.arxiv.org/rss/cs.NE",
                "venue": "arXiv",
                "feed_type": "arxiv",
                "description": "Neural and Evolutionary Computing papers from arXiv",
            },
        ],
    },
    # ============================================================
    # Computer Science - Conferences
    # ============================================================
    {
        "category": "Computer Science - Conferences",
        "feeds": [
            {
                "name": "ACM Computing Surveys",
                "url": "https://dl.acm.org/action/showFeed?jc=acm&type=etoc&feed=rss",
                "venue": "ACM Computing Surveys",
                "feed_type": "journal",
                "description": "ACM Computing Surveys (ACM CSUR)",
            },
            {
                "name": "IEEE Transactions on Pattern Analysis",
                "url": "https://ieeexplore.ieee.org/rssfeed/- TPAMI",
                "venue": "IEEE TPAMI",
                "feed_type": "journal",
                "description": "IEEE Transactions on Pattern Analysis and Machine Intelligence",
            },
            {
                "name": "NeurIPS Proceedings",
                "url": "https://papers.nips.cc/book/advances-in-neural-information-processing-systems-36-2023/rss",
                "venue": "NeurIPS",
                "feed_type": "conference",
                "description": "NeurIPS proceedings",
            },
        ],
    },
    # ============================================================
    # Nature Portfolio
    # ============================================================
    {
        "category": "Nature Portfolio",
        "feeds": [
            {
                "name": "Nature",
                "url": "https://www.nature.com/nature.rss",
                "venue": "Nature",
                "feed_type": "journal",
                "description": "Nature journal - highest impact scientific journal",
            },
            {
                "name": "Nature Communications",
                "url": "https://www.nature.com/ncomms.rss",
                "venue": "Nature Communications",
                "feed_type": "journal",
                "description": "Nature Communications - open access multidisciplinary journal",
            },
            {
                "name": "Nature Machine Intelligence",
                "url": "https://www.nature.com/natmachintell.rss",
                "venue": "Nature Machine Intelligence",
                "feed_type": "journal",
                "description": "Nature Machine Intelligence - AI/ML research",
            },
            {
                "name": "Scientific Reports",
                "url": "https://www.nature.com/srep.rss",
                "venue": "Scientific Reports",
                "feed_type": "journal",
                "description": "Scientific Reports - open access journal",
            },
        ],
    },
    # ============================================================
    # Science (AAAS)
    # ============================================================
    {
        "category": "Science (AAAS)",
        "feeds": [
            {
                "name": "Science",
                "url": "http://science.sciencemag.org/rss/current.xml",
                "venue": "Science",
                "feed_type": "journal",
                "description": "Science journal - AAAS",
            },
            {
                "name": "Science - All",
                "url": "http://science.sciencemag.org/rss/tw.xml",
                "venue": "Science",
                "feed_type": "journal",
                "description": "Science journal - All content",
            },
            {
                "name": "Science Translational Medicine",
                "url": "http://stm.sciencemag.org/rss/current.xml",
                "venue": "Science Translational Medicine",
                "feed_type": "journal",
                "description": "Science Translational Medicine",
            },
            {
                "name": "Science Advances",
                "url": "https://advances.sciencemag.org/rss.xml",
                "venue": "Science Advances",
                "feed_type": "journal",
                "description": "Science Advances - AAAS open access journal",
            },
        ],
    },
    # ============================================================
    # Cell Press
    # ============================================================
    {
        "category": "Cell Press",
        "feeds": [
            {
                "name": "Cell",
                "url": "https://www.cell.com/cell/rssfeed.xml",
                "venue": "Cell",
                "feed_type": "journal",
                "description": "Cell journal",
            },
            {
                "name": "Neuron",
                "url": "https://www.cell.com/neuron/rssfeed.xml",
                "venue": "Neuron",
                "feed_type": "journal",
                "description": "Neuron - neuroscience journal",
            },
            {
                "name": "Molecular Cell",
                "url": "https://www.cell.com/molcel/rssfeed.xml",
                "venue": "Molecular Cell",
                "feed_type": "journal",
                "description": "Molecular Cell",
            },
            {
                "name": "Cell Reports",
                "url": "https://www.cell.com/cell-reports/rssfeed.xml",
                "venue": "Cell Reports",
                "feed_type": "journal",
                "description": "Cell Reports - open access",
            },
        ],
    },
    # ============================================================
    # PLOS
    # ============================================================
    {
        "category": "PLOS",
        "feeds": [
            {
                "name": "PLOS ONE",
                "url": "https://journals.plos.org/plosone/feed",
                "venue": "PLOS ONE",
                "feed_type": "journal",
                "description": "PLOS ONE - all disciplines",
            },
            {
                "name": "PLOS Computational Biology",
                "url": "https://journals.plos.org/ploscompbiol/feed",
                "venue": "PLOS Computational Biology",
                "feed_type": "journal",
                "description": "PLOS Computational Biology",
            },
            {
                "name": "PLOS Machine Learning",
                "url": "https://journals.plos.org/plosml/feed",
                "venue": "PLOS Machine Learning",
                "feed_type": "journal",
                "description": "PLOS Machine Learning",
            },
        ],
    },
    # ============================================================
    # BioRxiv / MedRxiv
    # ============================================================
    {
        "category": "Preprints - Biology/Medicine",
        "feeds": [
            {
                "name": "bioRxiv - All",
                "url": "https://www.biorxiv.org/rss/all.xml",
                "venue": "bioRxiv",
                "feed_type": "arxiv",
                "description": "bioRxiv preprint server - all categories",
            },
            {
                "name": "bioRxiv - Molecular Biology",
                "url": "https://www.biorxiv.org/rss/mcb.xml",
                "venue": "bioRxiv",
                "feed_type": "arxiv",
                "description": "bioRxiv - Molecular Biology",
            },
            {
                "name": "bioRxiv - Neuroscience",
                "url": "https://www.biorxiv.org/rss/neurosci.xml",
                "venue": "bioRxiv",
                "feed_type": "arxiv",
                "description": "bioRxiv - Neuroscience",
            },
            {
                "name": "medRxiv - All",
                "url": "https://www.medrxiv.org/rss/all.xml",
                "venue": "medRxiv",
                "feed_type": "arxiv",
                "description": "medRxiv preprint server - all categories",
            },
        ],
    },
    # ============================================================
    # Physics
    # ============================================================
    {
        "category": "Physics",
        "feeds": [
            {
                "name": "Physical Review Letters",
                "url": "https://journals.aps.org/rss/physrevlett.1.xml",
                "venue": "Physical Review Letters",
                "feed_type": "journal",
                "description": "APS Physical Review Letters",
            },
            {
                "name": "Physical Review X",
                "url": "https://journals.aps.org/rss/physrevx.1.xml",
                "venue": "Physical Review X",
                "feed_type": "journal",
                "description": "APS Physical Review X",
            },
            {
                "name": "arXiv - Physics (physics)",
                "url": "https://rss.arxiv.org/rss/physics",
                "venue": "arXiv Physics",
                "feed_type": "arxiv",
                "description": "Physics papers from arXiv",
            },
        ],
    },
    # ============================================================
    # Chemistry
    # ============================================================
    {
        "category": "Chemistry",
        "feeds": [
            {
                "name": "JACS",
                "url": "https://pubs.acs.org/rss/journal/jacsat.xml",
                "venue": "JACS",
                "feed_type": "journal",
                "description": "Journal of the American Chemical Society",
            },
            {
                "name": "Chemical Science",
                "url": "https://pubs.rsc.org/en/rss/rssfeeds/cs/rss.xml",
                "venue": "Chemical Science",
                "feed_type": "journal",
                "description": "RSC Chemical Science",
            },
            {
                "name": "Nature Chemistry",
                "url": "https://www.nature.com/nchem.rss",
                "venue": "Nature Chemistry",
                "feed_type": "journal",
                "description": "Nature Chemistry",
            },
        ],
    },
    # ============================================================
    # Engineering
    # ============================================================
    {
        "category": "Engineering",
        "feeds": [
            {
                "name": "IEEE Access",
                "url": "https://ieeexplore.ieee.org/rssfeed/-/access",
                "venue": "IEEE Access",
                "feed_type": "journal",
                "description": "IEEE Access - open access",
            },
            {
                "name": "Nature Electronics",
                "url": "https://www.nature.com/natelec.rss",
                "venue": "Nature Electronics",
                "feed_type": "journal",
                "description": "Nature Electronics",
            },
            {
                "name": "Advanced Materials",
                "url": "https://onlinelibrary.wiley.com/rss/journal/10.1002/adma.xml",
                "venue": "Advanced Materials",
                "feed_type": "journal",
                "description": "Wiley Advanced Materials",
            },
        ],
    },
]


def get_presets_by_category(category: str) -> list[dict] | None:
    """Get preset feeds by category.
    
    Args:
        category: Category name
        
    Returns:
        List of feed configs or None
    """
    for preset in RSS_PRESETS:
        if preset["category"] == category:
            return preset["feeds"]
    return None


def get_all_preset_feeds() -> list[dict]:
    """Get all preset feeds as flat list.
    
    Returns:
        List of all feed configs
    """
    feeds = []
    for preset in RSS_PRESETS:
        feeds.extend(preset["feeds"])
    return feeds


def search_presets(query: str) -> list[dict]:
    """Search presets by query.
    
    Args:
        query: Search query
        
    Returns:
        List of matching feed configs
    """
    query_lower = query.lower()
    results = []

    for preset in RSS_PRESETS:
        for feed in preset["feeds"]:
            if (
                query_lower in feed["name"].lower()
                or query_lower in feed.get("description", "").lower()
                or query_lower in feed.get("venue", "").lower()
            ):
                results.append(feed)

    return results
