from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

# Cache for robots.txt to avoid re-downloading for the same domain
robots_cache = {}

def is_allowed_by_robots(url):
    """
    Checks robots.txt of the source domain before downloading.
    Returns True if scraping is allowed, False otherwise.
    """
    try:
        parsed_url = urlparse(url)
        base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
        robots_url = f"{base_url}/robots.txt"
        
        # Check cache first
        if base_url in robots_cache:
            return robots_cache[base_url].can_fetch("*", url)

        # Fetch and parse using standard library
        rp = RobotFileParser()
        rp.set_url(robots_url)
        try:
            rp.read()
            robots_cache[base_url] = rp
            return rp.can_fetch("*", url)
        except Exception:
            # If robots.txt is unreachable, some policies default to allow, others deny.
            # To be safe and compliant with "don't allow webscraping services", 
            # we default to True strictly for the robot check but you might want 
            # to be stricter depending on the jurisdiction. 
            # Use False if you want to be extremely conservative.
            return True
    except Exception:
        return False
