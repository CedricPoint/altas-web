import dns.resolver
from fastapi import HTTPException


def resolve_domain(domain: str) -> str:
    resolver = dns.resolver.Resolver()
    resolver.lifetime = 3.0
    resolver.timeout = 2.0

    try:
        answers = resolver.resolve(domain, "A")
        return answers[0].to_text()
    except Exception as exc:
        raise HTTPException(status_code=404, detail=f"Resolution DNS impossible: {exc}") from exc
