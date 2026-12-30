import os
import time

from dotenv import load_dotenv
from sqlmodel import Session, create_engine, func, select

from asaxiy.models import Buyurtma, Kategoriya, Mahsulot, Mijoz
from asaxiy.service import BuyurtmaSorovi, buyurtma_ber  # "xizmat" o'rniga o'z faylingiz nomi

load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"])

# 1-qadam: kategoriya, mahsulot va sinov mijozi
with Session(engine) as session:
    kategoriya = session.exec(
        select(Kategoriya).where(Kategoriya.nomi == "Uy vazifasi")
    ).first()
    if kategoriya is None:
        kategoriya = Kategoriya(nomi="Uy vazifasi")
        session.add(kategoriya)
        session.flush()  # kategoriya.id kerak, shuning uchun hozir yuboramiz

    daftar = Mahsulot(
        kategoriya_id=kategoriya.id,
        nomi="Uy vazifasi daftari",
        narxi=10000,
        ombor_qoldigi=5,
    )
    mijoz = Mijoz(
        ism="Sinov",
        familiya="Mijoz",
        telefon=f"sinov-{time.time_ns()}",  # telefon UNIQUE, har safar yangi bo'lsin
        manzil="Toshkent",
    )
    session.add_all([daftar, mijoz])
    session.commit()
    daftar_id, mijoz_id = daftar.id, mijoz.id


def holat() -> tuple[int, int]:
    """Bazadan yangidan o'qiydi: (qoldiq, shu mijozning buyurtmalari soni)."""
    with Session(engine) as session:
        qoldiq = session.get(Mahsulot, daftar_id).ombor_qoldigi
        soni = session.exec(
            select(func.count()).select_from(Buyurtma).where(Buyurtma.mijoz_id == mijoz_id)
        ).one()
        return qoldiq, soni


def urinish(nomi: str, soni: int) -> int | None:
    """Buyurtma beradi. O'tsa summani, xato bo'lsa None qaytaradi."""
    summa = None
    try:
        sorov = BuyurtmaSorovi(
            mijoz_id=mijoz_id,
            qatorlar=[{"mahsulot_id": daftar_id, "soni": soni}],
        )
        summa = buyurtma_ber(engine, sorov).umumiy_summa
        print(f"{nomi}: o'tdi, jami {summa} so'm")
    except ValueError as xato:
        print(f"{nomi}: XATO - {xato}")
    print("   qoldiq, buyurtmalar =", holat())
    input("   DBeaver'da ko'ring, keyin Enter bosing... ")
    return summa


print("Boshida: qoldiq, buyurtmalar =", holat())

# 2-qadam: 3 dona, o'tishi kerak
assert urinish("1-buyurtma (3 dona)", 3) == 30000
assert holat() == (2, 1)

# 3-qadam: 4 dona, xato chiqishi va hech narsa o'zgarmasligi kerak
assert urinish("2-buyurtma (4 dona)", 4) is None
assert holat() == (2, 1)

# 4-qadam: qolgan 2 dona, o'tishi kerak
assert urinish("3-buyurtma (2 dona)", 2) == 20000
assert holat() == (0, 2)

print("Hammasi to'g'ri: 5 -> 2 -> 2 -> 0")