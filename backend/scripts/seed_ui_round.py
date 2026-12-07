from __future__ import annotations

import os
import sys

from backend.auth import get_password_hash
from backend.marketplace.database import SessionLocal
from backend.marketplace.models import User

_MISSING_ENV_MSG = (
    "SEED_ADMIN_PASSWORD env 변수가 설정되지 않았습니다.\n"
    "부팅 환경에 admin 시드 비밀번호를 env로 전달하세요 (보안상 리포에 비밀번호를 포함하지 않습니다)."
)


def upsert(round_key: str) -> None:
    admin_email = 'ui.admin.round@devanalysis.local'
    admin_password = os.getenv("SEED_ADMIN_PASSWORD", "").strip()
    if not admin_password:
        print(_MISSING_ENV_MSG)
        raise SystemExit(2)
    target_map = {
        'A': ('ui.pod.round.a@devanalysis.local', 'ui_pod_round_a_20260426'),
        'B': ('ui.pod.round.b@devanalysis.local', 'ui_pod_round_b_20260426'),
    }
    target_email, target_username = target_map.get(round_key.upper(), target_map['A'])

    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == admin_email).first()
        if admin is None:
            admin = User(
                email=admin_email,
                username=admin_email,
                hashed_password=get_password_hash(admin_password),
                is_active=True,
                is_admin=True,
                is_superuser=True,
            )
        admin.username = admin_email
        admin.hashed_password = get_password_hash(admin_password)
        admin.is_active = True
        admin.is_admin = True
        admin.is_superuser = True
        db.add(admin)

        target = db.query(User).filter(User.email == target_email).first()
        if target is None:
            target = User(
                email=target_email,
                username=target_username,
                hashed_password=get_password_hash('x'),
                is_active=True,
                is_admin=False,
                is_superuser=False,
            )
        target.username = target_username
        target.is_active = True
        target.is_admin = False
        target.is_superuser = False
        db.add(target)

        db.commit()
        print(f'SEEDED_{round_key.upper()} admin={admin_email} target={target_username}')
    finally:
        db.close()


if __name__ == '__main__':
    upsert(sys.argv[1] if len(sys.argv) > 1 else 'A')
