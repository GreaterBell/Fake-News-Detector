import requests
from newspaper import Article
from bs4 import BeautifulSoup

class ArticleScraper:
    @staticmethod
    def scrape_article(url):
        """Extract article content from URL"""
        try:
            article = Article(url)
            article.download()
            article.parse()
            
            return {
                'title': article.title,
                'content': article.text,
                'source': article.source_url,
                'success': True
            }
        except Exception as e:
            # Fallback to BeautifulSoup if newspaper3k fails
            try:
                response = requests.get(url, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Try to extract title and content
                title = soup.find('title')
                title = title.get_text() if title else ''
                
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                
                # Get text
                text = soup.get_text()
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                content = ' '.join(chunk for chunk in chunks if chunk)
                
                return {
                    'title': title,
                    'content': content[:5000],  # Limit content
                    'source': url,
                    'success': True
                }
            except Exception as fallback_error:
                return {
                    'title': '',
                    'content': '',
                    'source': url,
                    'success': False,
                    'error': str(fallback_error)
                }