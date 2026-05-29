"""재귀적 웹 크롤러 - 링크를 자동으로 따라가며 수집"""

import logging
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from typing import Set, Optional
from .crawler import WebCrawler

logger = logging.getLogger(__name__)


class RecursiveCrawler(WebCrawler):
    """링크를 자동으로 따라가는 크롤러"""

    def __init__(self, config: dict):
        super().__init__(config)
        self.visited_urls: Set[str] = set()
        self.queue_urls: Set[str] = set()

    def extract_links(self, html: str, base_url: str, domain_filter: Optional[str] = None) -> list:
        """HTML에서 링크 추출"""
        links = []
        try:
            soup = BeautifulSoup(html, "html.parser")
            for link in soup.find_all("a", href=True):
                href = link["href"]

                # 상대 URL을 절대 URL로 변환
                absolute_url = urljoin(base_url, href)

                # 프래그먼트 제거
                absolute_url = absolute_url.split("#")[0]

                # 도메인 필터 적용
                if domain_filter:
                    link_domain = urlparse(absolute_url).netloc
                    if link_domain != domain_filter:
                        continue

                # 유효한 URL 확인
                if absolute_url.startswith("http"):
                    links.append(absolute_url)

        except Exception as e:
            logger.error(f"Error extracting links from {base_url}: {e}")

        return links

    def crawl_recursive(
        self,
        start_urls: list,
        max_pages: int = 50,
        max_depth: int = 3,
        same_domain_only: bool = True,
    ) -> list:
        """재귀적으로 웹 크롤링"""
        logger.info(
            f"Starting recursive crawl from {len(start_urls)} URLs "
            f"(max_pages={max_pages}, max_depth={max_depth})"
        )

        results = []
        self.visited_urls = set()
        self.queue_urls = set(start_urls)

        # 도메인 필터링
        domains = set()
        for url in start_urls:
            domain = urlparse(url).netloc
            domains.add(domain)

        depth_map = {url: 0 for url in start_urls}

        while self.queue_urls and len(results) < max_pages:
            # 큐에서 URL 가져오기
            url = self.queue_urls.pop()

            # 이미 방문한 URL 확인
            if url in self.visited_urls:
                continue

            # 최대 깊이 확인
            current_depth = depth_map.get(url, 0)
            if current_depth >= max_depth:
                logger.debug(f"Max depth reached for {url}")
                continue

            # URL 방문 표시
            self.visited_urls.add(url)

            logger.info(f"[{len(results)+1}/{max_pages}] Crawling: {url} (depth: {current_depth})")

            # 크롤링
            data = self.fetch(url)
            if not data:
                logger.warning(f"Failed to fetch {url}")
                continue

            # 텍스트 추출
            text = self.extract_text(data["content"], url)
            if not text:
                logger.warning(f"No text extracted from {url}")
                continue

            # 메타데이터 추출
            metadata = self.extract_metadata(data["content"], url)

            results.append({
                "url": url,
                "metadata": metadata,
                "text": text,
                "html": data["content"],
                "timestamp": data["timestamp"],
                "depth": current_depth,
            })

            # 새로운 링크 추출
            if current_depth < max_depth - 1:
                # 같은 도메인 필터 적용
                domain_filter = urlparse(url).netloc if same_domain_only else None

                new_links = self.extract_links(data["content"], url, domain_filter)

                for link in new_links:
                    # 이미 방문했거나 큐에 있으면 스킵
                    if link not in self.visited_urls and link not in self.queue_urls:
                        self.queue_urls.add(link)
                        depth_map[link] = current_depth + 1

                logger.debug(f"Found {len(new_links)} new links from {url}")

        logger.info(
            f"Recursive crawl complete: {len(results)} pages, "
            f"{len(self.visited_urls)} visited URLs"
        )

        return results

    def get_crawl_stats(self) -> dict:
        """크롤링 통계 반환"""
        return {
            "visited_urls": len(self.visited_urls),
            "queued_urls": len(self.queue_urls),
            "total_urls": len(self.visited_urls) + len(self.queue_urls),
        }
