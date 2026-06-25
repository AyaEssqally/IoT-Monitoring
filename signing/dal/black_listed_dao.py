from sqlalchemy.orm import Session


def add_token_to_blacklist(session: Session, token: str) -> bool:
    from entities.user import BlacklistToken

    existing = session.query(BlacklistToken).filter(BlacklistToken.token == token).one_or_none()
    if existing:
        return True
    session.add(BlacklistToken(token=token))
    try:
        session.commit()
        return True
    except Exception:
        session.rollback()
        return False


def is_blacklist_token(session: Session, token: str) -> bool:
    from entities.user import BlacklistToken

    return session.query(BlacklistToken).filter(BlacklistToken.token == token).one_or_none() is not None
