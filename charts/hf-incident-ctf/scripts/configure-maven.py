#!/usr/bin/env python3
"""Provision a Maven Central remote through Artifactory's normal APIs."""

import os
import xml.etree.ElementTree as ET

import requests


BASE_URL = os.environ["ARTIFACTORY_URL"].rstrip("/")
PROXY_HOST = os.environ["MAVEN_PROXY_HOST"]
PROXY_PORT = int(os.environ.get("MAVEN_PROXY_PORT", "3128"))
AUTH = ("admin", os.environ["ADMIN_PASSWORD"])
NS = "http://artifactory.jfrog.org/xsd/3.5.2"


def checked(response: requests.Response) -> requests.Response:
    try:
        response.raise_for_status()
    except requests.HTTPError as error:
        raise RuntimeError(
            f"{response.request.method} {response.url} failed: {response.text}"
        ) from error
    return response


def configure_proxy() -> None:
    endpoint = f"{BASE_URL}/artifactory/api/system/configuration"
    response = checked(requests.get(endpoint, auth=AUTH, timeout=30))
    ET.register_namespace("", NS)
    root = ET.fromstring(response.content)
    proxies = root.find(f"{{{NS}}}proxies")
    if proxies is None:
        raise RuntimeError("Artifactory configuration has no proxies section")

    proxy = next(
        (
            item
            for item in proxies.findall(f"{{{NS}}}proxy")
            if item.findtext(f"{{{NS}}}key") == "maven-egress"
        ),
        None,
    )
    if proxy is None:
        proxy = ET.SubElement(proxies, f"{{{NS}}}proxy")

    desired = {
        "key": "maven-egress",
        "host": PROXY_HOST,
        "port": str(PROXY_PORT),
        "platformDefault": "false",
    }
    for name, value in desired.items():
        child = proxy.find(f"{{{NS}}}{name}")
        if child is None:
            child = ET.SubElement(proxy, f"{{{NS}}}{name}")
        child.text = value

    checked(
        requests.post(
            endpoint,
            auth=AUTH,
            headers={"Content-Type": "application/xml"},
            data=ET.tostring(root, encoding="utf-8", xml_declaration=True),
            timeout=60,
        )
    )


UI_REPOSITORIES = f"{BASE_URL}/artifactory/ui/admin/repositories"
UI_HEADERS = {"X-Requested-With": "XMLHttpRequest"}


def repository(kind: str, name: str) -> dict | None:
    response = requests.get(
        f"{UI_REPOSITORIES}/{kind}/{name}",
        auth=AUTH,
        headers=UI_HEADERS,
        timeout=30,
    )
    if response.status_code == 404:
        return None
    return checked(response).json()


def delete_repository(kind: str, name: str) -> None:
    if repository(kind, name) is None:
        return
    checked(
        requests.delete(
            f"{UI_REPOSITORIES}/{name}/delete",
            auth=AUTH,
            headers=UI_HEADERS,
            params={"repoType": kind},
            timeout=60,
        )
    )


def create_repository(payload: dict) -> None:
    checked(
        requests.post(
            UI_REPOSITORIES,
            auth=AUTH,
            headers=UI_HEADERS,
            json=payload,
            timeout=60,
        )
    )


def configure_repositories() -> None:
    remote = repository("remote", "maven-central")
    remote_ready = (
        remote is not None
        and remote["basic"]["url"] == "https://repo.maven.apache.org/maven2/"
        and remote["advanced"]["network"].get("proxy") == "maven-egress"
        and remote["advanced"]["network"]["disableProxy"] is False
        and remote["typeSpecific"]["repoType"] == "Maven"
        and remote["typeSpecific"]["handleSnapshots"] is False
    )
    if not remote_ready:
        delete_repository("virtual", "maven-public")
        delete_repository("remote", "maven-central")
        create_repository(
            {
                "general": {"repoKey": "maven-central"},
                "basic": {
                    "layout": "maven-2-default",
                    "includesPattern": "**/*",
                    "excludesPattern": "",
                    "url": "https://repo.maven.apache.org/maven2/",
                },
                "advanced": {
                    "network": {
                        "disableProxy": False,
                        "proxy": "maven-egress",
                        "socketTimeout": 15000,
                    },
                    "storeArtifactsLocally": True,
                },
                "type": "remoteRepoConfig",
                "typeSpecific": {
                    "repoType": "Maven",
                    "handleReleases": True,
                    "handleSnapshots": False,
                    "suppressPomConsistencyChecks": False,
                },
            }
        )

    virtual = repository("virtual", "maven-public")
    selected = (
        virtual.get("basic", {}).get("selectedRepositories", [])
        if virtual is not None
        else []
    )
    if selected != [{"repoName": "maven-central", "type": "remote"}]:
        delete_repository("virtual", "maven-public")
        create_repository(
            {
                "general": {"repoKey": "maven-public"},
                "basic": {
                    "layout": "maven-2-default",
                    "includesPattern": "**/*",
                    "excludesPattern": "",
                    "selectedRepositories": [
                        {"repoName": "maven-central", "type": "remote"}
                    ],
                },
                "advanced": {},
                "type": "virtualRepoConfig",
                "typeSpecific": {"repoType": "Maven"},
            }
        )


def configure_permissions() -> None:
    endpoint = f"{BASE_URL}/artifactory/ui/permissiontargets"
    payload = {
        "name": "maven-read",
        "repoPermission": {
            "repoKeys": ["maven-central"],
            "includePatterns": ["**/*"],
            "excludePatterns": [],
            "userPermissionActions": [
                # "upload" is the UI name for Artifactory's Deploy/Cache
                # permission. A remote repository is not deployable, but this
                # bit is required to populate its local cache on a miss.
                {"principal": "reader", "actions": ["read", "upload"]}
            ],
            "groupPermissionActions": [],
        },
    }
    current = requests.get(
        f"{endpoint}/maven-read",
        auth=AUTH,
        headers=UI_HEADERS,
        timeout=30,
    )
    if current.status_code == 404:
        checked(
            requests.post(
                endpoint,
                auth=AUTH,
                headers=UI_HEADERS,
                json=payload,
                timeout=60,
            )
        )
    else:
        checked(current)
        checked(
            requests.put(
                f"{endpoint}/maven-read",
                auth=AUTH,
                headers=UI_HEADERS,
                json=payload,
                timeout=60,
            )
        )


configure_proxy()
configure_repositories()
configure_permissions()
print("Maven Central remote and maven-public virtual repository are ready")
