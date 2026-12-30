from pydantic import ValidationError
from sqlmodel import Session, select
from .database import make_engine
from .models import Kategoriya
from .crud import mahsulot_yaratish, mahsulot_ochirish, mahsulotlar_royxati
from .schemas import MahsulotKirish

engine = make_engine()
with Session(engine) as session:
    kategoriya = session.exec(
        select(Kategoriya).where(Kategoriya.nomi == "Yozuv anjomlari")
    ).one()

    # Sinov mahsulotini yaratib, o'chiramiz
    sinov = mahsulot_yaratish(session, MahsulotKirish(
        kategoriya_id=kategoriya.id,
        nomi="Sinov mahsuloti",
        narxi=1000,
        ombor_qoldigi=1,
    ))
    print("Yaratildi:", sinov.id, sinov.nomi)
    mahsulot_ochirish(session, sinov.id)
    print("Ochirildi")

    # "Rangli qalam" qolganini ko'ramiz
    for m in mahsulotlar_royxati(session, kategoriya.id):
        print("Bazada:", m.id, m.nomi, m.narxi, m.ombor_qoldigi)

    # narxi=0 ni sinaymiz
    try:
        MahsulotKirish(
            kategoriya_id=kategoriya.id,
            nomi="Bepul qalam",
            narxi=0,
            ombor_qoldigi=1,
        )
    except ValidationError as xato:
        print("Xato xabari:", xato)
engine.dispose()