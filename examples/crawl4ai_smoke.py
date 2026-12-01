import asyncio

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig


async def main() -> None:
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            "raw://<h1>Prueba de Crawl4AI</h1>",
            config=CrawlerRunConfig(process_in_browser=True),
        )
        assert result.success, result.error_message
        assert "# Prueba de Crawl4AI" in result.markdown.raw_markdown
        print(result.markdown.raw_markdown)


if __name__ == "__main__":
    asyncio.run(main())
