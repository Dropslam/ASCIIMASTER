"""저작권 검증기"""

import logging
import re
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)


class CopyrightChecker:
    def __init__(self, config: Dict):
        self.config = config
        self.allowed_licenses = set(config["allowed_licenses"])
        self.suspicious_keywords = config["suspicious_keywords"]

    def check_license(self, metadata: Dict) -> Tuple[bool, str]:
        """라이선스 정보 확인"""
        # 메타데이터에서 라이선스 찾기
        license_info = metadata.get("license") or ""

        for allowed in self.allowed_licenses:
            if allowed.lower() in license_info.lower():
                return True, f"Found license: {allowed}"

        return False, "No recognized open license found"

    def check_copyright_text(self, text: str) -> Tuple[bool, str]:
        """텍스트에서 저작권 표시 확인"""
        if not text:
            return True, "No content to check"

        text_lower = text.lower()

        # 의심 키워드 확인
        for keyword in self.suspicious_keywords:
            if keyword.lower() in text_lower:
                return False, f"Found suspicious keyword: {keyword}"

        # 저작권 기호 확인 (© 2024 등)
        copyright_pattern = r"©|&copy;|\(c\)|copyright"
        if re.search(copyright_pattern, text_lower):
            # "All rights reserved" 포함 여부 확인
            if "all rights reserved" in text_lower:
                return False, "Found 'All rights reserved'"
            return None, "Found copyright notice (ambiguous)"

        return True, "No clear copyright restrictions found"

    def check_metadata(self, metadata: Dict) -> Tuple[bool, str]:
        """메타데이터 기반 체크"""
        # Open Graph 라이선스 확인
        og_license = metadata.get("og:license")
        if og_license and any(
            l.lower() in og_license.lower() for l in self.allowed_licenses
        ):
            return True, f"Open Graph license: {og_license}"

        # Creative Commons 확인
        cc_pattern = r"creativecommons|cc-by|cc0"
        if cc_pattern in str(metadata).lower():
            return True, "Creative Commons license detected"

        return None, "No license metadata found"

    def check_domain_whitelist(self, url: str) -> Tuple[bool, str]:
        """도메인 화이트리스트"""
        whitelist = [
            "wikipedia.org",  # CC-BY-SA
            "commons.wikimedia.org",  # CC-BY/CC0
            "github.com",  # Various open licenses
            "arxiv.org",  # Open research
            "gutenberg.org",  # Public domain
            "archive.org",  # Various
            "opendata",  # Open data initiatives
        ]

        return any(d in url.lower() for d in whitelist), url

    def check(self, metadata: Dict, text: str, url: str) -> Dict:
        """종합 저작권 체크"""
        result = {
            "url": url,
            "is_safe": False,
            "confidence": 0.0,
            "reasons": [],
            "warnings": [],
        }

        # 도메인 화이트리스트
        is_whitelisted, _ = self.check_domain_whitelist(url)
        if is_whitelisted:
            result["is_safe"] = True
            result["confidence"] = 0.95
            result["reasons"].append("Domain is whitelisted")
            return result

        # 라이선스 확인
        license_ok, license_msg = self.check_license(metadata)
        if license_ok:
            result["is_safe"] = True
            result["confidence"] = 0.9
            result["reasons"].append(license_msg)
        else:
            result["warnings"].append(license_msg)

        # 메타데이터 확인
        metadata_ok, metadata_msg = self.check_metadata(metadata)
        if metadata_ok:
            result["is_safe"] = True
            result["confidence"] = 0.85
            result["reasons"].append(metadata_msg)
        elif metadata_ok is None:
            result["warnings"].append(metadata_msg)

        # 텍스트 저작권 표시 확인
        copyright_ok, copyright_msg = self.check_copyright_text(text)
        if copyright_ok is False:
            result["is_safe"] = False
            result["confidence"] = 0.1
            result["reasons"] = [copyright_msg]
        elif copyright_ok is None:
            result["warnings"].append(copyright_msg)

        # 확신도 조정
        if result["warnings"] and result["is_safe"]:
            result["confidence"] *= 0.8

        return result
