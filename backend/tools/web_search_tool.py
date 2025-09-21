"""
Web Search Tool for internet searches and web content retrieval.
Provides web search capabilities using various search providers.
"""

import asyncio
import aiohttp
import json
import re
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
import logging
from bs4 import BeautifulSoup
from urllib.parse import quote_plus, urlparse

from backend.tools.base_tool import BaseTool, ToolConfig, ToolResult

logger = logging.getLogger(__name__)


@dataclass
class WebSearchConfig(ToolConfig):
    """Configuration for web search tool."""
    
    search_provider: str = "duckduckgo"  # duckduckgo, google, bing
    max_results: int = 10
    timeout_seconds: float = 30.0
    scrape_content: bool = True
    max_content_length: int = 5000
    user_agent: str = "Mozilla/5.0 (compatible; AIAgent/1.0)"
    api_key: Optional[str] = None  # For providers requiring API keys


class WebSearchTool(BaseTool):
    """
    Web search tool for searching the internet and retrieving content.
    
    Features:
    - Multiple search providers (DuckDuckGo, Google, Bing)
    - Web page content scraping
    - HTML to text conversion
    - Search result ranking
    - Content summarization
    """
    
    def __init__(self, config: Optional[WebSearchConfig] = None):
        """Initialize web search tool."""
        if config is None:
            config = WebSearchConfig(
                name="web_search",
                description="Search the web and retrieve content",
                version="1.0.0"
            )
        super().__init__(config)
        
        # Headers for web requests
        self.headers = {
            'User-Agent': config.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        
    def get_schema(self) -> Dict[str, Any]:
        """Get tool schema for validation."""
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query"
                },
                "operation": {
                    "type": "string",
                    "enum": ["search", "fetch", "summarize"],
                    "description": "Operation type",
                    "default": "search"
                },
                "url": {
                    "type": "string",
                    "description": "URL to fetch content from"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results",
                    "default": 10
                },
                "provider": {
                    "type": "string",
                    "enum": ["duckduckgo", "google", "bing"],
                    "description": "Search provider",
                    "default": "duckduckgo"
                }
            },
            "required": []
        }
        
    async def _execute_internal(self, **kwargs) -> ToolResult:
        """Execute web search operation."""
        operation = kwargs.get('operation', 'search')
        
        try:
            if operation == 'search':
                return await self._search_web(
                    kwargs.get('query', ''),
                    kwargs.get('max_results', self.config.max_results),
                    kwargs.get('provider', self.config.search_provider)
                )
            elif operation == 'fetch':
                return await self._fetch_content(kwargs.get('url', ''))
            elif operation == 'summarize':
                return await self._summarize_content(
                    kwargs.get('url', ''),
                    kwargs.get('query', '')
                )
            else:
                return ToolResult(
                    success=False,
                    error=f"Unknown operation: {operation}"
                )
                
        except Exception as e:
            logger.error(f"Web search error: {e}")
            return ToolResult(
                success=False,
                error=str(e)
            )
    
    async def _search_web(
        self,
        query: str,
        max_results: int,
        provider: str
    ) -> ToolResult:
        """Perform web search."""
        if not query:
            return ToolResult(
                success=False,
                error="Search query is required"
            )
        
        try:
            # Select search provider
            if provider == "duckduckgo":
                results = await self._search_duckduckgo(query, max_results)
            elif provider == "google":
                results = await self._search_google(query, max_results)
            elif provider == "bing":
                results = await self._search_bing(query, max_results)
            else:
                return ToolResult(
                    success=False,
                    error=f"Unknown search provider: {provider}"
                )
            
            # Optionally scrape content from results
            if self.config.scrape_content and results:
                for result in results[:3]:  # Scrape top 3 results
                    if 'url' in result:
                        try:
                            content = await self._scrape_page(result['url'])
                            result['content_preview'] = content[:500]
                        except Exception as e:
                            logger.warning(f"Failed to scrape {result['url']}: {e}")
            
            return ToolResult(
                success=True,
                data={
                    'query': query,
                    'provider': provider,
                    'results_count': len(results),
                    'results': results
                }
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Search failed: {str(e)}"
            )
    
    async def _search_duckduckgo(
        self,
        query: str,
        max_results: int
    ) -> List[Dict[str, Any]]:
        """Search using DuckDuckGo (no API key required)."""
        results = []
        
        # DuckDuckGo HTML search URL
        url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
        
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url,
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=self.config.timeout_seconds)
            ) as response:
                if response.status != 200:
                    raise Exception(f"Search failed with status {response.status}")
                
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                # Parse search results
                for result_div in soup.find_all('div', class_='result'):
                    if len(results) >= max_results:
                        break
                    
                    # Extract title
                    title_elem = result_div.find('a', class_='result__a')
                    if not title_elem:
                        continue
                    
                    # Extract URL
                    url_elem = result_div.find('a', class_='result__url')
                    if not url_elem:
                        continue
                    
                    # Extract snippet
                    snippet_elem = result_div.find('a', class_='result__snippet')
                    
                    result = {
                        'title': title_elem.get_text(strip=True),
                        'url': self._clean_duckduckgo_url(url_elem.get('href', '')),
                        'snippet': snippet_elem.get_text(strip=True) if snippet_elem else '',
                        'source': 'duckduckgo'
                    }
                    
                    results.append(result)
        
        return results
    
    def _clean_duckduckgo_url(self, url: str) -> str:
        """Clean DuckDuckGo redirect URL."""
        # DuckDuckGo URLs often have tracking redirects
        import re
        match = re.search(r'uddg=(.*?)&', url)
        if match:
            from urllib.parse import unquote
            return unquote(match.group(1))
        return url
    
    async def _search_google(
        self,
        query: str,
        max_results: int
    ) -> List[Dict[str, Any]]:
        """Search using Google Custom Search (requires API key)."""
        if not self.config.api_key:
            raise Exception("Google search requires API key")
        
        # Note: This is a placeholder for Google Custom Search API
        # In production, you would use the actual API
        results = []
        
        # Google Custom Search API endpoint
        # url = f"https://www.googleapis.com/customsearch/v1"
        # params = {
        #     'key': self.config.api_key,
        #     'cx': 'YOUR_SEARCH_ENGINE_ID',
        #     'q': query,
        #     'num': max_results
        # }
        
        # For now, return empty results
        logger.warning("Google search not fully implemented")
        return results
    
    async def _search_bing(
        self,
        query: str,
        max_results: int
    ) -> List[Dict[str, Any]]:
        """Search using Bing Search API (requires API key)."""
        if not self.config.api_key:
            raise Exception("Bing search requires API key")
        
        # Note: This is a placeholder for Bing Search API
        # In production, you would use the actual API
        results = []
        
        # Bing Web Search API endpoint
        # url = "https://api.bing.microsoft.com/v7.0/search"
        # headers = {
        #     'Ocp-Apim-Subscription-Key': self.config.api_key
        # }
        # params = {
        #     'q': query,
        #     'count': max_results
        # }
        
        # For now, return empty results
        logger.warning("Bing search not fully implemented")
        return results
    
    async def _fetch_content(self, url: str) -> ToolResult:
        """Fetch and parse content from a URL."""
        if not url:
            return ToolResult(
                success=False,
                error="URL is required"
            )
        
        try:
            content = await self._scrape_page(url)
            
            # Parse metadata
            metadata = await self._extract_metadata(url)
            
            return ToolResult(
                success=True,
                data={
                    'url': url,
                    'content': content[:self.config.max_content_length],
                    'content_length': len(content),
                    'metadata': metadata,
                    'truncated': len(content) > self.config.max_content_length
                }
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to fetch content: {str(e)}"
            )
    
    async def _scrape_page(self, url: str) -> str:
        """Scrape and extract text content from a web page."""
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url,
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=self.config.timeout_seconds)
            ) as response:
                if response.status != 200:
                    raise Exception(f"Failed to fetch page: {response.status}")
                
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                
                # Get text content
                text = soup.get_text()
                
                # Clean up text
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = ' '.join(chunk for chunk in chunks if chunk)
                
                return text
    
    async def _extract_metadata(self, url: str) -> Dict[str, Any]:
        """Extract metadata from a web page."""
        metadata = {'url': url}
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    url,
                    headers=self.headers,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Extract title
                    title = soup.find('title')
                    if title:
                        metadata['title'] = title.get_text(strip=True)
                    
                    # Extract meta description
                    description = soup.find('meta', attrs={'name': 'description'})
                    if description:
                        metadata['description'] = description.get('content', '')
                    
                    # Extract meta keywords
                    keywords = soup.find('meta', attrs={'name': 'keywords'})
                    if keywords:
                        metadata['keywords'] = keywords.get('content', '')
                    
                    # Extract Open Graph data
                    og_title = soup.find('meta', property='og:title')
                    if og_title:
                        metadata['og_title'] = og_title.get('content', '')
                    
                    og_description = soup.find('meta', property='og:description')
                    if og_description:
                        metadata['og_description'] = og_description.get('content', '')
                    
                    # Extract author
                    author = soup.find('meta', attrs={'name': 'author'})
                    if author:
                        metadata['author'] = author.get('content', '')
                    
        except Exception as e:
            logger.warning(f"Failed to extract metadata: {e}")
        
        return metadata
    
    async def _summarize_content(
        self,
        url: str,
        query: str = ''
    ) -> ToolResult:
        """Fetch and summarize content from a URL."""
        try:
            # Fetch content
            content_result = await self._fetch_content(url)
            
            if not content_result.success:
                return content_result
            
            content = content_result.data['content']
            
            # Simple extractive summarization
            # In production, you might use an LLM for this
            sentences = content.split('. ')
            
            # If query provided, find relevant sentences
            if query:
                query_words = set(query.lower().split())
                scored_sentences = []
                
                for sentence in sentences:
                    sentence_words = set(sentence.lower().split())
                    score = len(query_words.intersection(sentence_words))
                    scored_sentences.append((score, sentence))
                
                # Sort by relevance
                scored_sentences.sort(key=lambda x: x[0], reverse=True)
                summary_sentences = [s[1] for s in scored_sentences[:5]]
            else:
                # Take first 5 sentences
                summary_sentences = sentences[:5]
            
            summary = '. '.join(summary_sentences) + '.'
            
            return ToolResult(
                success=True,
                data={
                    'url': url,
                    'summary': summary,
                    'query': query,
                    'full_content_length': len(content),
                    'summary_length': len(summary),
                    'metadata': content_result.data.get('metadata', {})
                }
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to summarize content: {str(e)}"
            )
    
    def __str__(self) -> str:
        """String representation."""
        return f"WebSearchTool(provider={self.config.search_provider})"
