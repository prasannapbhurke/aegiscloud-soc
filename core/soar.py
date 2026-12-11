"""
Security Orchestration, Automation, and Response (SOAR) Engine.
Executes remediation playbooks, updates blocklists, and audits actions.
"""
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from core.database import SessionLocal
from core.models import BlockedEntity, SecurityAlert, AuditAction

class SOAREngine:
    def __init__(self):
        pass

    def block_ip(self, ip_address: str, reason: str, actor: str = "AUTO_SOAR_PLAYBOOK", session=None) -> Dict[str, Any]:
        """Add IP to firewall blocklist and audit action."""
        if not ip_address:
            return {"success": False, "message": "Missing IP address"}
        
        own_session = False
        if session is None:
            session = SessionLocal()
            own_session = True

        try:
            # Check session.new first for uncommitted objects
            pending = [obj for obj in session.new if isinstance(obj, BlockedEntity) and obj.entity_type == "IP" and obj.entity_value == ip_address]
            if pending:
                pending[0].is_active = True
                pending[0].reason = reason
                status_msg = f"IP {ip_address} block policy refreshed."
            else:
                existing = session.query(BlockedEntity).filter(
                    BlockedEntity.entity_type == "IP",
                    BlockedEntity.entity_value == ip_address
                ).first()

                if existing:
                    existing.is_active = True
                    existing.reason = reason
                    status_msg = f"IP {ip_address} block policy refreshed."
                else:
                    new_block = BlockedEntity(
                        entity_type="IP",
                        entity_value=ip_address,
                        reason=reason,
                        blocked_by=actor,
                        is_active=True
                    )
                    session.add(new_block)
                    status_msg = f"IP {ip_address} successfully added to Cloud WAF / Firewall Blocklist."

            # Audit record
            audit = AuditAction(
                action_type="FIREWALL_BLOCK_IP",
                target=ip_address,
                performed_by=actor,
                details=f"Blocked due to: {reason}"
            )
            session.add(audit)
            if own_session:
                session.commit()
            return {"success": True, "message": status_msg}
        finally:
            if own_session:
                session.close()

    def unblock_entity(self, entity_id: int, actor: str = "SOC_ANALYST") -> Dict[str, Any]:
        """Remove IP or user from active blocklist."""
        session = SessionLocal()
        try:
            item = session.query(BlockedEntity).filter(BlockedEntity.id == entity_id).first()
            if not item:
                return {"success": False, "message": "Entity not found"}
            item.is_active = False
            
            audit = AuditAction(
                action_type="UNBLOCK_ENTITY",
                target=f"{item.entity_type}:{item.entity_value}",
                performed_by=actor,
                details="Manually unblocked by security analyst."
            )
            session.add(audit)
            session.commit()
            return {"success": True, "message": f"{item.entity_type} {item.entity_value} has been unblocked."}
        finally:
            session.close()

    def revoke_user_identity(self, user_identity: str, reason: str, actor: str = "AUTO_SOAR_PLAYBOOK", session=None) -> Dict[str, Any]:
        """Quarantine cloud account credentials and revoke active sessions."""
        if not user_identity:
            return {"success": False, "message": "Missing user identity"}

        own_session = False
        if session is None:
            session = SessionLocal()
            own_session = True

        try:
            pending = [obj for obj in session.new if isinstance(obj, BlockedEntity) and obj.entity_type == "USER_ACCOUNT" and obj.entity_value == user_identity]
            if pending:
                pending[0].is_active = True
                pending[0].reason = reason
            else:
                existing = session.query(BlockedEntity).filter(
                    BlockedEntity.entity_type == "USER_ACCOUNT",
                    BlockedEntity.entity_value == user_identity
                ).first()

                if existing:
                    existing.is_active = True
                    existing.reason = reason
                else:
                    new_block = BlockedEntity(
                        entity_type="USER_ACCOUNT",
                        entity_value=user_identity,
                        reason=reason,
                        blocked_by=actor,
                        is_active=True
                    )
                    session.add(new_block)

            audit = AuditAction(
                action_type="REVOKE_IAM_SESSION",
                target=user_identity,
                performed_by=actor,
                details=f"Deactivated active tokens and access keys: {reason}"
            )
            session.add(audit)
            if own_session:
                session.commit()
            return {"success": True, "message": f"Cloud IAM user {user_identity} sessions revoked and keys deactivated."}
        finally:
            if own_session:
                session.close()

    def execute_auto_playbook(self, alert_dict: Dict[str, Any], session=None) -> Optional[str]:
        """
        Evaluate alert severity and trigger automated response playbooks:
        - Critical SQLi / Exploit / C2 -> Instantly block Source IP
        - Critical IAM compromise -> Instantly revoke user identity
        """
        sev = alert_dict.get("severity")
        rule_id = alert_dict.get("rule_id", "")
        ip = alert_dict.get("source_ip")
        user = alert_dict.get("user_identity")

        # Auto-block high-risk IP
        if sev == "CRITICAL" and ip and not ip.startswith("10.") and not ip.startswith("192.168."):
            self.block_ip(ip, f"Triggered by {rule_id}: {alert_dict.get('rule_name')}", session=session)
            return f"AUTO_BLOCKED_IP_{ip}"

        # Auto-revoke compromised IAM user
        if rule_id in ("RULE-AWS-001", "RULE-AWS-002") and user and user != "root":
            self.revoke_user_identity(user, f"Triggered by {rule_id}: {alert_dict.get('rule_name')}", session=session)
            return f"AUTO_REVOKED_USER_{user}"

        return None
