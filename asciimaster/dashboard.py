"""실시간 CLI 대시보드"""

import time
from datetime import datetime, timedelta
from typing import Optional, Dict
from rich.live import Live
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, BarColumn, DownloadColumn, TransferSpeedColumn
from rich.text import Text
from rich.console import Console


ASCIIMASTER_ART = """
▗▄▖  ▗▄▄▖ ▗▄▄▖▗▄▄▄▖▗▄▄▄▖▗▖  ▗▖ ▗▄▖  ▗▄▄▖▗▄▄▄▖▗▄▄▄▖▗▄▄▖
▐▌ ▐▌▐▌   ▐▌     █    █  ▐▛▚▞▜▌▐▌ ▐▌▐▌     █  ▐▌   ▐▌ ▐▌
▐▛▀▜▌ ▝▀▚▖▐▌     █    █  ▐▌  ▐▌▐▛▀▜▌ ▝▀▚▖  █  ▐▛▀▀▘▐▛▀▚▖
▐▌ ▐▌▗▄▄▞▘▝▚▄▄▖▗▄█▄▖▗▄█▄▖▐▌  ▐▌▐▌ ▐▌▗▄▄▞▘  █  ▐▙▄▄▖▐▌ ▐▌
         LLM Training Data Collector
"""

ASCIIMASTER_ART_SIMPLE = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║          ◄◄◄ ASCIIMASTER ►►►                                ║
    ║                                                               ║
    ║       LLM Training Data Collector                            ║
    ║                                                               ║
    ║    Web Crawler | Copyright Checker | Language Detection     ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
"""


class CollectionStats:
    """수집 통계"""

    def __init__(self):
        self.start_time = time.time()
        self.processed = 0
        self.saved = 0
        self.failed = 0
        self.current_url = ""
        self.total_tokens = 0
        self.copyright_safe = 0
        self.copyright_unsafe = 0
        self.by_language = {}
        self.by_category = {}

    @property
    def elapsed_seconds(self) -> float:
        return time.time() - self.start_time

    @property
    def elapsed_time(self) -> str:
        elapsed = self.elapsed_seconds
        hours = int(elapsed // 3600)
        minutes = int((elapsed % 3600) // 60)
        seconds = int(elapsed % 60)

        if hours > 0:
            return f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"

    @property
    def tokens_per_minute(self) -> float:
        if self.elapsed_seconds < 60:
            return 0
        return (self.total_tokens / self.elapsed_seconds) * 60

    @property
    def urls_per_minute(self) -> float:
        if self.elapsed_seconds < 60:
            return 0
        return (self.processed / self.elapsed_seconds) * 60

    def update_language(self, language: str, confidence: float):
        """언어 통계 업데이트"""
        if language not in self.by_language:
            self.by_language[language] = 0
        self.by_language[language] += 1

    def update_category(self, category: str, confidence: float):
        """카테고리 통계 업데이트"""
        if category not in self.by_category:
            self.by_category[category] = 0
        self.by_category[category] += 1


class CollectionDashboard:
    """실시간 수집 대시보드"""

    def __init__(self):
        self.console = Console()
        self.stats = CollectionStats()
        self.is_running = False

    def render_dashboard(self) -> Panel:
        """대시보드 렌더링"""
        tables = []

        # 1. 메인 통계
        main_table = Table.grid(padding=1)
        main_table.add_row(
            Text(ASCIIMASTER_ART, style="cyan")
        )

        # 2. 실시간 통계
        stats_table = Table(show_header=False, box=None, padding=(0, 2))

        # 진행 상황
        total_status = (
            f"[bold green]✓ Processed:[/] {self.stats.processed} "
            f"[bold cyan]| Saved:[/] {self.stats.saved} "
            f"[bold yellow]| Failed:[/] {self.stats.failed}"
        )
        stats_table.add_row(total_status)

        # 토큰 통계
        tokens_status = (
            f"[bold magenta]◆ Total Tokens:[/] {self.stats.total_tokens:,} "
            f"[bold blue]| Speed:[/] {self.stats.tokens_per_minute:.1f} tokens/min"
        )
        stats_table.add_row(tokens_status)

        # URL 속도
        speed_status = (
            f"[bold green]⚡ URL Speed:[/] {self.stats.urls_per_minute:.2f} urls/min "
            f"[bold yellow]| Elapsed:[/] {self.stats.elapsed_time}"
        )
        stats_table.add_row(speed_status)

        # 3. 현재 작업
        current_table = Table(show_header=False, box=None, padding=(0, 2))
        if self.stats.current_url:
            url_display = self.stats.current_url
            if len(url_display) > 80:
                url_display = url_display[:77] + "..."
            current_table.add_row(f"[bold cyan]⟳ Processing:[/] {url_display}")
        else:
            current_table.add_row("[gray]⟳ Waiting for URL...[/]")

        # 4. 저작권 통계
        copyright_table = Table(show_header=False, box=None, padding=(0, 2))
        safe_pct = (
            (self.stats.copyright_safe / self.stats.saved * 100)
            if self.stats.saved > 0
            else 0
        )
        copyright_status = (
            f"[bold green]✓ Copyright Safe:[/] {self.stats.copyright_safe} ({safe_pct:.1f}%) "
            f"[bold red]✗ Unsafe:[/] {self.stats.copyright_unsafe}"
        )
        copyright_table.add_row(copyright_status)

        # 5. 언어별 분포
        lang_table = Table(title="Languages", show_header=False, box=None, padding=(0, 1))
        for lang, count in sorted(
            self.stats.by_language.items(), key=lambda x: x[1], reverse=True
        )[:5]:
            bar = "█" * (count // max(1, max(self.stats.by_language.values()) // 20))
            lang_table.add_row(f"  {lang:<10} {bar} {count}")

        # 6. 카테고리별 분포
        cat_table = Table(title="Categories", show_header=False, box=None, padding=(0, 1))
        for cat, count in sorted(
            self.stats.by_category.items(), key=lambda x: x[1], reverse=True
        )[:5]:
            bar = "█" * (count // max(1, max(self.stats.by_category.values()) // 20))
            cat_table.add_row(f"  {cat:<15} {bar} {count}")

        # 7. 전체 조합
        grid = Table.grid(padding=1)
        grid.add_row(stats_table)
        grid.add_row(current_table)
        grid.add_row(copyright_table)
        grid.add_row()  # 빈 줄
        grid.add_row(lang_table, "  ", cat_table)

        return Panel(
            grid,
            title="[bold cyan]ASCIIMASTER Collection Dashboard[/]",
            border_style="cyan",
            padding=(1, 2),
        )

    def start(self):
        """대시보드 시작"""
        self.is_running = True

    def stop(self):
        """대시보드 중지"""
        self.is_running = False

    def update(self, **kwargs):
        """통계 업데이트"""
        for key, value in kwargs.items():
            if hasattr(self.stats, key):
                setattr(self.stats, key, value)

    def increment(self, field: str, amount: int = 1):
        """필드 증가"""
        current = getattr(self.stats, field, 0)
        setattr(self.stats, field, current + amount)

    def set_current_url(self, url: str):
        """현재 URL 설정"""
        self.stats.current_url = url

    def add_tokens(self, count: int):
        """토큰 추가"""
        self.stats.total_tokens += count

    def add_language(self, language: str, confidence: float = 1.0):
        """언어 추가"""
        self.stats.update_language(language, confidence)

    def add_category(self, category: str, confidence: float = 1.0):
        """카테고리 추가"""
        self.stats.update_category(category, confidence)

    def display(self):
        """대시보드 표시 (한 번)"""
        self.console.clear()
        self.console.print(self.render_dashboard())

    def live_display(self, update_interval: float = 0.5):
        """실시간 대시보드 표시 (제너레이터)"""
        with Live(self.render_dashboard(), refresh_per_second=2) as live:
            while self.is_running:
                live.update(self.render_dashboard())
                time.sleep(update_interval)


class SimpleDashboard:
    """간단한 진행 표시 대시보드"""

    def __init__(self, total: int):
        self.console = Console()
        self.total = total
        self.progress = Progress(
            "[progress.description]{task.description}",
            BarColumn(),
            "[progress.percentage]{task.percentage:>3.0f}%",
            "•",
            DownloadColumn(),
            "•",
            TransferSpeedColumn(),
        )

    def __enter__(self):
        self.task_id = self.progress.add_task(
            "[cyan]Collecting...", total=self.total
        )
        self.progress.start()
        return self

    def __exit__(self, *args):
        self.progress.stop()

    def advance(self, amount: int = 1):
        self.progress.advance(self.task_id, amount)

    def update(self, description: str):
        self.progress.update(self.task_id, description=description)
