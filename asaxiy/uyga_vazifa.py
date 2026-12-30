from sqlmodel import Session, select
from .database import make_engine
from .models import Kategoriya
from .crud import mahsulot_yaratish, mahsulot_olish, mahsulot_yangilash, mahsulot_ochirish
from .schemas import MahsulotKirish, MahsulotYangilash

engine = make_engine()
with Session(engine) as session:
    # Tayyor kategoriyani nomi bo'yicha topamiz
    kategoriya = session.exec(
        select(Kategoriya).where(Kategoriya.nomi == "Yozuv anjomlari")
    ).one()

    # CREATE
    chizgich = mahsulot_yaratish(session, MahsulotKirish(
        kategoriya_id=kategoriya.id,
        nomi="Rangli qalam",
        narxi=18000,
        ombor_qoldigi=10,
    ))
    print("Yaratildi:", chizgich.id, chizgich.nomi)

    # READ
    topilgan = mahsulot_olish(session, chizgich.id)
    print("Topildi:", topilgan.nomi, topilgan.narxi, topilgan.ombor_qoldigi)

    # UPDATE: faqat narx
    yangi = mahsulot_yangilash(session, chizgich.id, MahsulotYangilash(narxi=20000))
    print("Yangilandi:", yangi.nomi, yangi.narxi, yangi.ombor_qoldigi)




engine.dispose()