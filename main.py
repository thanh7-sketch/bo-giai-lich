from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

app = FastAPI()

class DonMoi(BaseModel):
    ma_don_moi: str
    ma_hang: str
    so_luong: int
    han_giao: str

class LichHienTai(BaseModel):
    Ma_Don: str
    Ma_Hang: str
    May: str
    So_Luong: int
    Bat_Dau: str
    Ket_Thuc: str

class DinhMuc(BaseModel):
    Ma_Hang: str
    May: str
    Thoi_Gian_1_SP_Phut: float

class DuLieuDauVao(BaseModel):
    don_moi: DonMoi
    lich_hien_tai: List[LichHienTai]
    dinh_muc: List[DinhMuc]

def gio_sang_phut(gio_str: str) -> int:
    h, m = map(int, gio_str.split(":"))
    return h * 60 + m

def phut_sang_gio(phut: int) -> str:
    return f"{phut // 60:02d}:{phut % 60:02d}"

@app.get("/")
def kiem_tra_song():
    return {"trang_thai": "Bo giai san xuat dang hoat dong tot!"}

@app.post("/chen-don")
def tim_cho_chen_don(data: DuLieuDauVao):
    don = data.don_moi
    han_giao_phut = gio_sang_phut(don.han_giao)
    ket_qua = []
    may_phu_hop = [dm for dm in data.dinh_muc if dm.Ma_Hang == don.ma_hang]

    for dm in may_phu_hop:
        thoi_gian_can = int(don.so_luong * dm.Thoi_Gian_1_SP_Phut)
        lich_may = [l for l in data.lich_hien_tai if l.May == dm.May]
        lich_may.sort(key=lambda x: gio_sang_phut(x.Bat_Dau))

        moc_bat_dau = 480  # 08:00 sáng
        for don_cu in lich_may:
            bd_cu = gio_sang_phut(don_cu.Bat_Dau)
            kt_cu = gio_sang_phut(don_cu.Ket_Thuc)
            if bd_cu - moc_bat_dau >= thoi_gian_can:
                kt_moi = moc_bat_dau + thoi_gian_can
                ket_qua.append({
                    "may": dm.May,
                    "bat_dau": phut_sang_gio(moc_bat_dau),
                    "ket_thuc": phut_sang_gio(kt_moi),
                    "kip_han": kt_moi <= han_giao_phut,
                    "ghi_chu": "Chèn vào khe trống giữa ca"
                })
                break
            moc_bat_dau = max(moc_bat_dau, kt_cu)
        else:
            kt_moi = moc_bat_dau + thoi_gian_can
            ket_qua.append({
                "may": dm.May,
                "bat_dau": phut_sang_gio(moc_bat_dau),
                "ket_thuc": phut_sang_gio(kt_moi),
                "kip_han": kt_moi <= han_giao_phut,
                "ghi_chu": "Xếp nối đuôi cuối lịch hiện tại"
            })

    return {"don_moi": don.ma_don_moi, "cac_phuong_an": ket_qua}
