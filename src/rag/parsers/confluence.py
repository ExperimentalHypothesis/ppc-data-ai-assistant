import tempfile
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
from pydantic import BaseModel

from docling.document_converter import DocumentConverter
from docling_core.types import DoclingDocument

from src.rag.parsers.abstract import Parser


class ParsedConfluencePage(BaseModel):
    """Processed document with content and metadata."""
    content: str
    markdown: str
    title: str
    page_id: str
    url: Optional[str] = None
    version: Optional[int] = None
    service: Optional[str] = None
    raw_html: Optional[str] = None
    docling_document: Optional[DoclingDocument] = None


class ConfluencePageParser(Parser):
    """
    Processor for Confluence pages using Docling for maximum control over document parsing.
    Processes raw Confluence page data into structured documents.
    """

    def __init__(self, converter: Optional[DocumentConverter] = None):
        self.logger = logging.getLogger(__name__)
        self.converter = DocumentConverter()

    def parse(self, raw_pages: List[Dict[str, Any]]) -> List[ParsedConfluencePage]: # mypy
        """
        Process a list of raw Confluence pages into structured documents.
        
        Args:
            raw_pages: Raw page data from ConfluenceLoader.fetch_subsection()
            
        Returns:
            List of ProcessedDocument objects with clean content and metadata
        """
        processed_docs = []
        
        for page in raw_pages:
            try:
                processed_doc = self._parse_single_page(page)
                if processed_doc:
                    processed_docs.append(processed_doc)
                    self.logger.info(f"Processed page: {processed_doc.title}")
                    
            except Exception as e:
                page_title = page.get('title', 'Unknown')
                self.logger.error(f"Failed to process page '{page_title}': {e}")
                
        self.logger.info(f"Successfully processed {len(processed_docs)} documents")
        return processed_docs

    def _parse_single_page(self, page: Dict[str, Any]) -> Optional[ParsedConfluencePage]:
        """
        Process a single Confluence page with Docling.
        
        Args:
            page: Raw page dictionary from Confluence API
            
        Returns:
            ProcessedDocument or None if processing fails
        """
        try:
            # Extract basic metadata
            page_id = page.get('id', '')
            title = page.get('title', 'Untitled')
            version = page.get('version', {}).get('number', None)
            
            # Extract HTML content
            html_content = self._extract_html_content(page)
            if not html_content:
                self.logger.warning(f"No content found for page: {title}")
                return None

            # Process with Docling
            docling_doc = self._convert_html_to_docling(html_content, title)
            if not docling_doc:
                self.logger.error(f"Failed to convert page with Docling: {title}")
                return None
            
            # Extract clean content and markdown
            html_content = self._extract_html_content(page)
            clean_content = self._extract_clean_content(docling_doc)
            markdown_content = self._extract_markdown(docling_doc)
            service = self._extract_service_name(page)
            url = self._build_page_url(page)
            
            return ParsedConfluencePage(
                content=clean_content,
                markdown=markdown_content,
                title=title,
                page_id=page_id,
                url=url,
                version=version,
                service=service,
                raw_html=html_content,
                docling_document=docling_doc
            )
            
        except Exception as e:
            self.logger.error(f"Error processing page {page.get('title', 'Unknown')}: {e}")
            return None

    def _extract_html_content(self, page: Dict[str, Any]) -> str:
        """Extract HTML content from Confluence page data."""
        body = page.get('body', {})
        
        # Try different content formats
        if 'storage' in body and 'value' in body['storage']:
            return body['storage']['value']
        elif 'view' in body and 'value' in body['view']:
            return body['view']['value']
        elif 'export_view' in body and 'value' in body['export_view']:
            return body['export_view']['value']
        
        return ""

    def _convert_html_to_docling(self, html_content: str, title: str) -> Optional[DoclingDocument]:
        """Convert HTML content to DoclingDocument using temporary file."""
        try:
            with tempfile.NamedTemporaryFile(
                mode='w', 
                delete=False, 
                suffix='.html', 
                encoding='utf-8'
            ) as tmp_file:
                
                # Wrap content in proper HTML structure
                full_html = f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <title>{title}</title>
                    <meta charset="utf-8">
                </head>
                <body>
                    {html_content}
                </body>
                </html>
                """
                
                tmp_file.write(full_html)
                tmp_file.flush()
                
                # Convert with Docling
                result = self.converter.convert(tmp_file.name)
                
                # Clean up temporary file
                Path(tmp_file.name).unlink(missing_ok=True)
                
                return result.document
                
        except Exception as e:
            self.logger.error(f"Docling conversion failed for '{title}': {e}")
            return None

    def _extract_clean_content(self, docling_doc: DoclingDocument) -> str:
        """Extract clean text content from DoclingDocument."""
        try:
            return docling_doc.export_to_text()
        except Exception as e:
            self.logger.error(f"Failed to extract text content: {e}")
            return ""

    def _extract_markdown(self, docling_doc: DoclingDocument) -> str:
        """Extract markdown content from DoclingDocument."""
        try:
            return docling_doc.export_to_markdown()
        except Exception as e:
            self.logger.error(f"Failed to extract markdown content: {e}")
            return ""

    def _extract_service_name(self, page: Dict[str, Any]) -> str:
        """Extract service name from page ancestors (similar to your existing logic)."""
        ancestors = page.get('ancestors', [])
        
        for i, ancestor in enumerate(ancestors):
            ancestor_title = ancestor.get('title', '').lower()
            
            if ancestor_title == 'services':
                # Next ancestor should be the service name
                if i + 1 < len(ancestors):
                    return ancestors[i + 1].get('title', 'Unknown Service')
                break
                
        return 'Unknown Service'

    def _build_page_url(self, page: Dict[str, Any]) -> Optional[str]:
        """Build the full page URL from page data."""
        try:
            # Extract base URL and page ID
            links = page.get('_links', {})
            if 'webui' in links:
                # If webui link is relative, you might need to prepend base URL
                webui = links['webui']
                if webui.startswith('/'):
                    # You'll need to get base_url from settings or pass it in
                    return f"https://your-confluence-instance.com{webui}"
                return webui
            
            # Fallback: construct URL manually
            page_id = page.get('id')
            if page_id:
                return f"https://your-confluence-instance.com/pages/viewpage.action?pageId={page_id}"
                
        except Exception as e:
            self.logger.error(f"Failed to build page URL: {e}")
            
        return None
