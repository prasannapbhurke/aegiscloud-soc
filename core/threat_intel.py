"""
Threat Intelligence Feed Lookup and Reputation Engine.
"""
from core.database import SessionLocal
from core.models import ThreatIntelItem, BlockedEntity

class ThreatIntelEngine:
    def __init__(self):
        self._refresh_cache()

    def _refresh_cache(self):
        session = SessionLocal()
        try:
            items = session.query(ThreatIntelItem).all()
            self.indicators = {item.indicator.lower(): item for item in items}
            blocked = session.query(BlockedEntity).filter(BlockedEntity.is_active == True).all()
            self.blocked_ips = {b.entity_value for b in blocked if b.entity_type == "IP"}
            self.blocked_users = {b.entity_value.lower() for b in blocked if b.entity_type == "USER_ACCOUNT"}
        finally:
            session.close()

    def check_ip(self, ip_address: str):
        """Returns threat intel record if IP is known malicious, else None."""
        if not ip_address:
            return None
        ip_clean = ip_address.strip().lower()
        if ip_clean in self.indicators:
            item = self.indicators[ip_clean]
            return {
                "matched": True,
                "category": item.category,
                "confidence": item.confidence,
                "threat_actor": item.threat_actor,
                "description": item.description
            }
        return None

    def check_user_agent(self, user_agent: str):
        """Returns threat intel record if user agent is suspicious."""
        if not user_agent:
            return None
        ua_clean = user_agent.strip().lower()
        for ind, item in self.indicators.items():
            if ind in ua_clean:
                return {
                    "matched": True,
                    "category": item.category,
                    "confidence": item.confidence,
                    "threat_actor": item.threat_actor,
                    "description": item.description
                }
        return None

    def is_blocked(self, entity_type: str, value: str) -> bool:
        """Check if an entity is currently quarantined or blocked."""
        if not value:
            return False
        val_clean = value.strip().lower()
        if entity_type == "IP":
            return val_clean in self.blocked_ips
        elif entity_type in ("USER", "USER_ACCOUNT"):
            return val_clean in self.blocked_users
        return False
