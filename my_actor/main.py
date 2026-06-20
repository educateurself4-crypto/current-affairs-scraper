from apify import Actor
import requests
from bs4 import BeautifulSoup

async def main():
    async with Actor:
        # 1. Grab the input URL from the user (or use a default for testing)
        actor_input = await Actor.get_input() or {}
        url = actor_input.get('url', 'https://example.com') # We will set the real URL in the UI later

        Actor.log.info(f'Scraping current affairs from: {url}')

        try:
            # 2. Fetch the page with a standard User-Agent
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            # 3. Parse and clean the HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove noisy elements
            for script in soup(["script", "style", "nav", "footer", "header", "aside"]):
                script.extract()
                
            # Extract text and clean up whitespace
            text = soup.get_text(separator='\n')
            lines = (line.strip() for line in text.splitlines())
            clean_text = '\n'.join(line for line in lines if line)

            # 4. Push the data to Apify's storage
            await Actor.push_data({
                'source_url': url,
                'raw_text': clean_text[:8000] # Limiting size so we don't blow up the LLM context window later
            })
            
            Actor.log.info('Successfully scraped and saved the content!')

        except Exception as e:
            Actor.log.error(f'Failed to scrape {url}: {str(e)}')
            await Actor.push_data({'error': str(e), 'source_url': url})

if __name__ == '__main__':
    import asyncio
    asyncio.run(main())