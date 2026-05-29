"""웹 크롤러 - robots.txt 준수, 레이트 제한"""

import requests
import time
import logging
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from typing import Optional, List, Dict

logger = logging.getLogger(__name__)


class WebCrawler:
    def __init__(self, config: Dict):
        self.config = config
        self.session = requests.Session()
        try:
            self.ua = UserAgent()
        except Exception:
            self.ua = None
        self.robots_cache = {}
        self.last_request_time = {}

    def can_fetch(self, url: str) -> bool:
        """robots.txt 확인"""
        if not self.config["respect_robots_txt"]:
            return True

        domain = urlparse(url).netloc
        if domain not in self.robots_cache:
            try:
                rp = RobotFileParser()
                robots_url = f"https://{domain}/robots.txt"
                rp.set_url(robots_url)
                rp.read()
                self.robots_cache[domain] = rp
                logger.debug(f"robots.txt loaded for {domain}")
            except Exception as e:
                logger.debug(f"Failed to fetch robots.txt for {domain}: {e}")
                # robots.txt를 읽을 수 없으면 접근 가능하다고 가정
                self.robots_cache[domain] = None
                return True

        rp = self.robots_cache[domain]
        if rp is None:
            return True

        try:
            result = rp.can_fetch("*", url)
            if not result:
                logger.debug(f"robots.txt blocks: {url}")
            return result
        except Exception as e:
            logger.debug(f"Error checking robots.txt for {url}: {e}")
            return True

    def rate_limit(self, domain: str):
        """도메인별 요청 간 대기"""
        delay = self.config["delay_between_requests"]
        if domain in self.last_request_time:
            elapsed = time.time() - self.last_request_time[domain]
            if elapsed < delay:
                time.sleep(delay - elapsed)
        self.last_request_time[domain] = time.time()

    def fetch(self, url: str) -> Optional[Dict]:
        """URL 접근"""
        domain = urlparse(url).netloc

        # robots.txt 확인
        if not self.can_fetch(url):
            logger.warning(f"robots.txt 제한: {url}")
            return None

        # 레이트 제한
        self.rate_limit(domain)

        # 재시도 로직
        for attempt in range(self.config["max_retries"]):
            try:
                # User-Agent 선택
                if self.ua:
                    try:
                        user_agent = self.ua.random
                    except Exception:
                        user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                else:
                    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

                headers = {"User-Agent": user_agent}
                response = self.session.get(
                    url,
                    headers=headers,
                    timeout=self.config["timeout"],
                )
                response.raise_for_status()

                return {
                    "url": url,
                    "status_code": response.status_code,
                    "content": response.text,
                    "headers": dict(response.headers),
                    "timestamp": time.time(),
                }
            except requests.exceptions.RequestException as e:
                if attempt == self.config["max_retries"] - 1:
                    logger.error(f"Failed to fetch {url}: {e}")
                    return None
                time.sleep(2 ** attempt)  # Exponential backoff

    def extract_text(self, html: str, url: str) -> Optional[str]:
        """HTML에서 텍스트 추출"""
        try:
            soup = BeautifulSoup(html, "html.parser")

            # 스크립트, 스타일 제거
            for script in soup(["script", "style"]):
                script.decompose()

            # 텍스트 추출
            text = soup.get_text(separator="\n", strip=True)
            return text if text else None
        except Exception as e:
            logger.error(f"Error extracting text from {url}: {e}")
            return None

    def extract_metadata(self, html: str, url: str) -> Dict:
        """메타데이터 추출"""
        try:
            soup = BeautifulSoup(html, "html.parser")
            metadata = {
                "url": url,
                "title": soup.title.string if soup.title else None,
                "description": None,
                "author": None,
                "license": None,
                "copyright": None,
            }

            # Meta tags에서 추출
            for meta in soup.find_all("meta"):
                name = meta.get("name", "").lower()
                content = meta.get("content", "")

                if name == "description":
                    metadata["description"] = content
                elif name == "author":
                    metadata["author"] = content
                elif name == "copyright":
                    metadata["copyright"] = content

            # Schema.org 데이터
            if schema := soup.find("script", {"type": "application/ld+json"}):
                metadata["schema"] = schema.string

            return metadata
        except Exception as e:
            logger.error(f"Error extracting metadata from {url}: {e}")
            return {}

    def crawl(self, urls: List[str], max_pages: Optional[int] = None) -> List[Dict]:
        """여러 URL 크롤링"""
        results = []
        for idx, url in enumerate(urls):
            if max_pages and idx >= max_pages:
                break

            logger.info(f"Crawling {url}")
            data = self.fetch(url)
            if data:
                metadata = self.extract_metadata(data["content"], url)
                text = self.extract_text(data["content"], url)
                results.append({
                    "url": url,
                    "metadata": metadata,
                    "text": text,
                    "html": data["content"],
                    "timestamp": data["timestamp"],
                })

        return results
