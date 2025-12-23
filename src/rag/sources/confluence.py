# src/rag/sources/confluence.py
from typing import List, Dict, Any, Optional
import requests
from src.config import Settings
from src.rag.sources.abstract import Source


class ConfluenceSource(Source):
    """
    Loads documents from a Confluence space.
    Can be configured to load:
    - An entire space.
    - A specific page and all its children.
    - A specific list of page IDs.
    """

    def __init__(
        self,
        settings: Settings,
        space_key: str,
        page_title: Optional[str] = None,
        page_ids: Optional[List[str]] = None,
    ):
        self.settings = settings
        self.space_key = space_key
        self.page_title = page_title
        self.page_ids = page_ids
        self.base_url = self.settings.CONFLUENCE_URL
        self.auth = (
            self.settings.CONFLUENCE_USER_EMAIL,
            self.settings.CONFLUENCE_API_TOKEN,
        )
        self.headers = {"Accept": "application/json"}

    def load(self) -> List[Dict[str, Any]]:
        """Load pages from Confluence based on the configuration."""
        if self.page_title:
            print(f"Loading section '{self.page_title}' and its children.")
            return self._fetch_subsection_by_title(self.page_title)
        elif self.page_ids:
            print("Loading specific page IDs.")
            return self._fetch_pages_by_ids(self.page_ids)
        else:
            print(f"Loading all pages from space '{self.space_key}'.")
            return self._fetch_all_pages_in_space()

    def _fetch_pages_by_ids(self, page_ids: List[str]) -> List[Dict[str, Any]]:
        pages = []
        for page_id in page_ids:
            page = self._get_page_by_id(page_id)
            if page:
                pages.append(page)
        return pages

    def _fetch_subsection_by_title(self, title: str) -> List[Dict[str, Any]]:
        parent_page = self._find_page_by_title(title)
        if not parent_page:
            print(f"Section '{title}' not found.")
            return []

        all_pages = [parent_page]
        all_pages.extend(self._get_all_children(parent_page["id"]))
        return all_pages

    def _fetch_all_pages_in_space(self) -> List[Dict[str, Any]]:
        # Implementation for fetching all pages in a space (can be added later)
        print("Fetching all pages in a space is not yet implemented.")
        return []

    def _get_page_by_id(self, page_id: str) -> Optional[Dict[str, Any]]:
        url = f"{self.base_url}/rest/api/content/{page_id}"
        params = {"expand": "body.storage,version,ancestors"}
        try:
            response = requests.get(
                url, auth=self.auth, headers=self.headers, params=params
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching page ID '{page_id}': {e}")
            return None

    def _find_page_by_title(self, title: str) -> Optional[Dict[str, Any]]:
        url = f"{self.base_url}/rest/api/content"
        params = {
            "spaceKey": self.space_key,
            "title": title,
            "expand": "body.storage,version,ancestors",
        }
        try:
            response = requests.get(
                url, auth=self.auth, headers=self.headers, params=params
            )
            response.raise_for_status()
            data = response.json()
            return data["results"][0] if data.get("results") else None
        except Exception as e:
            print(f"Error finding page '{title}': {e}")
            return None

    def _get_all_children(self, page_id: str) -> List[Dict[str, Any]]:
        children = []
        url = f"{self.base_url}/rest/api/content/{page_id}/child/page"
        params = {"expand": "body.storage,version,ancestors"}

        while url:
            try:
                response = requests.get(
                    url,
                    auth=self.auth,
                    headers=self.headers,
                    params=params if url else {},
                )
                response.raise_for_status()
                data = response.json()

                for child in data.get("results", []):
                    children.append(child)
                    children.extend(self._get_all_children(child["id"]))

                # Check for next page
                url = response.links.get("next", {}).get("url")
                params = {}  # Params are only for the first request
            except Exception as e:
                print(f"Error fetching children of page {page_id}: {e}")
                url = None  # Stop pagination on error

        return children
