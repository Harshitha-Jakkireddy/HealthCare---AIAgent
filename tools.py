from models import get_engine_and_session, Medication

engine, SessionLocal = get_engine_and_session()

def show_meds(user_id):
    session = SessionLocal()

    meds = session.query(Medication).filter_by(user_id=user_id).all()

    if not meds:
        return "No medications found."

    return "\n".join(
        f"{m.name} ({m.dose})"
        for m in meds
    )