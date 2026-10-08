#!/usr/bin/env python3
"""Generate docs/api-endpoints.md from the controllers, so it cannot drift.

Reads every versioned *Controller.java under */src/main, plus the public routes
of SecurityConfig. Prints nothing on success.

    python3 scripts/generate-api-endpoints.py          # rewrite the file
    python3 scripts/generate-api-endpoints.py --check  # exit 1 if it is stale (CI)
"""

from __future__ import annotations

import fnmatch
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "docs" / "api-endpoints.md"
SECURITY_CONFIG = ROOT / "app/src/main/java/br/com/castel/app/security/SecurityConfig.java"

MAPPING = re.compile(r"@(Get|Post|Put|Patch|Delete|Request)Mapping\b(?:\((.*?)\))?\s*$")
STRING = re.compile(r'"([^"]*)"')
ROLES = re.compile(r"hasRole\('(\w+)'\)|hasAnyRole\(([^)]*)\)")
SIMPLE_ROLE_EXPRESSION = re.compile(r"^\s*has(Any)?Role\([^)]*\)\s*$")


@dataclass(frozen=True)
class Endpoint:
    verb: str
    path: str
    access: str
    body: str
    response: str
    location: str


def tracked_controllers() -> list[Path]:
    listing = subprocess.run(
        ["git", "ls-files", "*/src/main/*Controller.java"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    )
    return [ROOT / line for line in listing.stdout.split()]


def public_routes() -> list[str]:
    source = SECURITY_CONFIG.read_text(encoding="utf-8")
    block = re.search(r"PUBLIC_ROUTES\s*=\s*\{(.*?)\}", source, re.S)
    return STRING.findall(block.group(1)) if block else []


def is_public(path: str, routes: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, route.replace("/**", "*")) or path == route for route in routes)


def annotation_value(text: str, name: str) -> str | None:
    match = re.search(rf"@{name}\((.*)\)\s*$", text)
    return match.group(1) if match else None


def roles_of(expression: str) -> str:
    """'ADMIN, WAITER' for a plain role check; the expression itself when it says more."""
    expression = expression.strip().strip('"')
    if SIMPLE_ROLE_EXPRESSION.match(expression):
        names: list[str] = []
        for single, many in ROLES.findall(expression):
            names.extend([single] if single else re.findall(r"'(\w+)'", many))
        return ", ".join(names)
    return f"`{expression}`"


def mapping_path(arguments: str | None) -> str:
    if not arguments:
        return ""
    found = STRING.findall(arguments)
    return found[0] if found else ""


def signature_from(lines: list[str], start: int) -> tuple[str, int]:
    """The method signature from its first line up to the opening brace."""
    parts: list[str] = []
    index = start
    while index < len(lines):
        parts.append(lines[index].strip())
        if "{" in lines[index] or lines[index].rstrip().endswith(";"):
            break
        index += 1
    return " ".join(parts), index


def describe_signature(signature: str, constants: dict[str, str]) -> tuple[str, str]:
    head = signature.split("(", 1)[0].split()
    # [..., "public", ReturnType, methodName]
    response = head[-2] if len(head) >= 2 else ""
    body_match = re.search(r"@RequestBody\s+([\w<>, ?]+?)\s+\w+\s*[,)]", signature)
    body = body_match.group(1) if body_match else ""
    query = re.findall(r'@RequestParam\((?:[^)]*?name\s*=\s*)?"(\w+)"', signature)
    headers = re.findall(r'@RequestHeader\((?:[^)]*?name\s*=\s*)?(?:"([\w-]+)"|(\w+_HEADER))', signature)
    extras = [f"?{name}" for name in query] + [
        f"header {literal or constants.get(constant, constant)}" for literal, constant in headers
    ]
    if extras:
        body = (body + " · " if body else "") + " ".join(extras)
    if response == "void":
        response = "—"
    return body, response


def parse(path: Path, routes: list[str]) -> tuple[str, str, list[Endpoint]]:
    source = path.read_text(encoding="utf-8")
    lines = source.splitlines()
    relative = path.relative_to(ROOT).as_posix()
    constants = dict(re.findall(r"static final String (\w+)\s*=\s*\"([^\"]*)\"", source))
    class_index = next(i for i, line in enumerate(lines) if re.search(r"\bclass\s+\w+Controller\b", line))
    header = "\n".join(lines[:class_index])
    class_name = re.search(r"class\s+(\w+)", lines[class_index]).group(1)

    base = ""
    class_access = ""
    profile = ""
    for line in lines[:class_index]:
        stripped = line.strip()
        if stripped.startswith("@RequestMapping"):
            base = mapping_path(annotation_value(stripped, "RequestMapping"))
        elif stripped.startswith("@PreAuthorize"):
            class_access = roles_of(annotation_value(stripped, "PreAuthorize") or "")
        elif stripped.startswith("@Profile"):
            profile = ", ".join(STRING.findall(stripped))
    del header

    endpoints: list[Endpoint] = []
    pending: dict[str, str] = {}
    index = class_index + 1
    while index < len(lines):
        stripped = lines[index].strip()
        mapping = MAPPING.match(stripped)
        if mapping and mapping.group(1) != "Request":
            pending["verb"] = mapping.group(1).upper()
            pending["path"] = mapping_path(mapping.group(2))
            pending["line"] = str(index + 1)
        elif stripped.startswith("@PreAuthorize"):
            pending["access"] = roles_of(annotation_value(stripped, "PreAuthorize") or "")
        elif pending.get("verb") and stripped.startswith("public "):
            signature, index = signature_from(lines, index)
            body, response = describe_signature(signature, constants)
            full_path = base + pending["path"]
            access = pending.get("access") or class_access
            if is_public(full_path, routes):
                access = "público"
            elif not access:
                access = "autenticado"
            endpoints.append(Endpoint(
                verb=pending["verb"],
                path=full_path,
                access=access,
                body=body,
                response=response,
                location=f"{relative}:{pending['line']}",
            ))
            pending = {}
        elif stripped and not stripped.startswith("@") and not stripped.startswith("//") \
                and not stripped.startswith("*") and not stripped.startswith("/*") and pending.get("verb") is None:
            pending = {k: v for k, v in pending.items() if k == "access"} if stripped.startswith("@") else {}
        index += 1

    title = class_name + (f" · perfil `{profile}`" if profile else "")
    return relative.split("/", 1)[0], title, endpoints


def render() -> str:
    routes = public_routes()
    by_module: dict[str, list[tuple[str, list[Endpoint]]]] = {}
    for controller in tracked_controllers():
        module, title, endpoints = parse(controller, routes)
        if endpoints:
            by_module.setdefault(module, []).append((title, endpoints))

    out = [
        "# Endpoints da API",
        "",
        "> **Gerado** por `scripts/generate-api-endpoints.py` a partir dos controllers.",
        "> Não edite à mão: rode o script. O CI falha se este arquivo estiver desatualizado.",
        "",
        "Este arquivo diz **que rotas existem e quem acessa**. O formato exato do corpo e da",
        "resposta está na classe citada em cada linha, no mesmo pacote `web/` do controller,",
        "e o comportamento executável está no arquivo `.http` do recurso em `http/`.",
        "Tipo de front se escreve a partir do `*Response.java`, nunca daqui.",
        "",
        f"Rotas públicas, sem token: {', '.join(f'`{r}`' for r in routes)}.",
        "",
    ]
    for module in sorted(by_module):
        out += [f"## {module}", ""]
        for title, endpoints in sorted(by_module[module]):
            out += [
                f"### {title}",
                "",
                "| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |",
                "|---|---|---|---|---|---|",
            ]
            for e in endpoints:
                body = f"`{e.body}`" if e.body else "—"
                response = f"`{e.response}`" if e.response not in ("", "—") else "—"
                out.append(
                    f"| {e.verb} | `{e.path}` | {e.access} | {body} | {response} | `{e.location}` |"
                )
            out.append("")
    return "\n".join(out)


def main() -> int:
    content = render()
    if "--check" in sys.argv:
        current = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
        if current != content:
            print(
                f"{OUTPUT.relative_to(ROOT)} está desatualizado. "
                "Rode: python3 scripts/generate-api-endpoints.py",
                file=sys.stderr,
            )
            return 1
        return 0
    OUTPUT.write_text(content, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
