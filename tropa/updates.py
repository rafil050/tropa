"""Проверка новых версий Tropa и ссылки для обратной связи на GitHub."""

from __future__ import annotations

import platform
import re
import ssl
import urllib.request
import json
from dataclasses import dataclass
from urllib.parse import urlencode

from . import APP_VERSION, REPO_URL


def parse_version(text: str) -> tuple[int, ...]:
    match = re.search(r"(\d+)\.(\d+)\.(\d+)", text or "")
    return tuple(int(x) for x in match.groups()) if match else (0, 0, 0)


def is_newer(candidate: str, current: str = APP_VERSION) -> bool:
    return parse_version(candidate) > parse_version(current)


@dataclass(frozen=True)
class LatestReleaseInfo:
    version: str
    asset_url: str
    release_url: str


LATEST_RELEASE_API = f"https://api.github.com/repos/rafil050/tropa/releases/latest"


def _latest_release_payload(proxy: str | None, timeout: float) -> dict:
    proxies = {"http": proxy, "https": proxy} if proxy else {}
    opener = urllib.request.build_opener(
        urllib.request.ProxyHandler(proxies),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()),
    )
    request = urllib.request.Request(
        LATEST_RELEASE_API,
        headers={
            "User-Agent": "Tropa",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with opener.open(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def installer_asset_url(payload: dict) -> str:
    """Браузерная ссылка на установщик из assets последнего релиза."""
    for asset in payload.get("assets", []):
        name = str(asset.get("name") or "")
        url = str(asset.get("browser_download_url") or "")
        if re.match(r"(?i)^Tropa-Setup.*\.exe$", name) and url:
            return url
    return f"{REPO_URL}/releases/latest"


def latest_release_info(proxy: str | None = None, timeout: float = 15) -> LatestReleaseInfo | None:
    """Latest GitHub release and its Windows installer asset."""
    payload = _latest_release_payload(proxy, timeout)
    tag = str(payload.get("tag_name") or "")
    version_match = re.search(r"(\d+\.\d+\.\d+)", tag)
    if not version_match:
        return None
    return LatestReleaseInfo(
        version=version_match.group(1),
        asset_url=installer_asset_url(payload),
        release_url=f"{REPO_URL}/releases/latest",
    )


def latest_release(proxy: str | None = None, timeout: float = 15) -> str | None:
    info = latest_release_info(proxy, timeout)
    return info.version if info else None


def release_page(version: str | None = None) -> str:
    """Всегда ссылка на последний релиз, независимо от переданного номера."""
    return f"{REPO_URL}/releases/latest"


def _system() -> str:
    if platform.system() == "Windows":
        release, build = platform.release(), platform.version()
        return f"Windows {release} ({build})"
    return f"{platform.system()} {platform.release()}"


def idea_url() -> str:
    """Форма «Предложить улучшение» с уже подставленной версией."""
    return f"{REPO_URL}/issues/new?" + urlencode({"template": "idea.yml", "version": APP_VERSION})


def bug_url(core_version: str | None = None) -> str:
    """Форма «Сообщить об ошибке» с версией программы, ядра и Windows (без личных данных)."""
    fields = {"template": "bug.yml", "version": APP_VERSION, "os": _system()}
    if core_version:
        fields["core"] = core_version
    return f"{REPO_URL}/issues/new?" + urlencode(fields)
