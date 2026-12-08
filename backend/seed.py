"""Nạp và cập nhật dữ liệu chuẩn từ tài liệu. Chạy lại nhiều lần sẽ cập nhật nội dung mới nhất."""
from database import SessionLocal, engine, Base
import models
from models import Rank, WasteType, DisposalGuide, ScanHistory

Base.metadata.create_all(bind=engine)

RANKS = [("Đồng", 0), ("Bạc", 100), ("Vàng", 500), ("Kim Cương", 1500)]

# (code, name_vi, group_name, bin_color, description, instructions)
# "code" phải khớp với LABEL_TO_CODE trong classifier.py.
WASTE = [
    (
        "cardboard",
        "Bìa cứng",
        "tai_che",
        "Nâu",
        "Thùng/hộp giấy ép nhiều lớp. Tái chế tốt khi sạch, khô; mất giá trị nếu dính bẩn hoặc phủ nhựa/sáp.",
        (
            "Phân loại: Sạch, khô → Tái chế | Dính dầu, thức ăn, ẩm → Rác còn lại\n"
            "Cách xử lý:\n"
            "- Gỡ sạch băng keo, nhãn, xốp, dây buộc.\n"
            "- Gấp phẳng thùng.\n"
            "- Giữ khô ráo, gom chung nhóm giấy (bỏ phần dính bẩn nặng vào rác còn lại).\n"
            "Lưu ý: Không trộn bìa dính dầu mỡ, ẩm ướt hay băng keo vào rác tái chế vì dễ làm hỏng cả lô giấy."
        ),
    ),
    (
        "plastic",
        "Nhựa gia dụng",
        "tai_che",
        "Xanh dương",
        "Nhựa phổ biến gồm PET (1) (chai nước), HDPE (2) (can, chai sữa/tẩy rửa), PP (5) (nắp, hộp thức ăn) dễ tái chế. Nhựa số 7, túi nilon, màng mỏng và bao bì nhiều lớp thường khó tái chế.",
        (
            "Phân loại: Chai/hộp PET, HDPE, PP sạch → Tái chế | Túi nilon, ống hút, màng mỏng, nhựa số 7 → Rác còn lại (hoặc thu gom riêng)\n"
            "Cách xử lý:\n"
            "- Đổ sạch, tráng nước và để ráo (đặc biệt với đồ đựng thực phẩm).\n"
            "- Tháo nhãn, nắp nếu dễ tách (hoặc đậy lại nếu cùng chất liệu/theo quy định địa phương).\n"
            "- Ép dẹt chai, phân theo mã nhựa nếu có thể.\n"
            "- Vỏ chứa hóa chất độc hại: làm rỗng, không rửa xuống cống, xử lý theo rác nguy hại.\n"
            "Lưu ý: Không bỏ túi nilon, ống hút, màng ghép vào thùng tái chế thông thường. Không tái sử dụng chai hóa chất đựng thực phẩm và không đốt nhựa tại nhà."
        ),
    ),
    (
        "paper",
        "Giấy",
        "tai_che",
        "Vàng",
        "Giấy sạch (giàu sợi cellulose) dễ tái tạo thành giấy mới. Giấy in nhiệt (phủ hóa chất) và giấy dính dầu mỡ, thực phẩm không thể tái chế thông thường.",
        (
            "Phân loại: Giấy A4, báo sạch → Tái chế | Hóa đơn in nhiệt, giấy sáp, giấy dính dầu/ẩm → Rác còn lại\n"
            "Cách xử lý:\n"
            "- Tháo sạch ghim, kẹp giấy, băng dính, nhựa và vật cứng.\n"
            "- Xếp gọn, giữ khô ráo.\n"
            "- Bỏ giấy sạch vào thùng tái chế; bỏ giấy dính dầu, giấy sáp, giấy ghép nhựa và hóa đơn in nhiệt vào rác còn lại.\n"
            "Lưu ý: Không bỏ giấy ướt, dính thức ăn vào thùng tái chế. Không cố rửa giấy dính dầu mỡ vì sợi giấy đã hỏng, không thể phục hồi."
        ),
    ),
    (
        "metal",
        "Kim loại",
        "tai_che",
        "Xám",
        "Lon nhôm, hộp thiếc/thép có giá trị thu hồi cao, tái chế được nhiều lần. Cần làm trống và làm sạch trước khi thu gom.",
        (
            "Phân loại: Lon nhôm, hộp thiếc sạch → Tái chế | Vỏ đựng hóa chất nguy hại → Rác nguy hại\n"
            "Cách xử lý:\n"
            "- Đổ sạch cặn, tráng nước (với lon/hộp thực phẩm) và để khô.\n"
            "- Ép dẹt lon nhôm (nếu an toàn); gập mép hộp thiếc sắc tránh đứt tay.\n"
            "- Tháo nhãn, nắp nếu dễ tách.\n"
            "- Gom riêng vào thùng tái chế kim loại hoặc điểm thu mua phế liệu.\n"
            "Lưu ý: Cẩn thận mép cắt sắc nhọn. Không nén lon còn chứa khí/chất lỏng. Không bỏ vỏ thuốc BVTV, dầu nhớt, dung môi vào thùng tái chế thông thường."
        ),
    ),
    (
        "glass",
        "Thủy tinh",
        "tai_che",
        "Xanh lá",
        "Chai/lọ thủy tinh nguyên vẹn có thể tái sử dụng hoặc tái chế. Mảnh vỡ dễ gây thương tích nên thường không thu gom tái chế sinh hoạt; pha lê, gốm sứ có cấu tạo khác nên không tái chế chung.",
        (
            "Phân loại: Chai/lọ sạch, nguyên vẹn → Tái chế | Mảnh vỡ → Rác còn lại (trừ khi có điểm thu hồi riêng) | Vỏ chứa hóa chất độc hại → Rác nguy hại\n"
            "Cách xử lý:\n"
            "- Chai nguyên vẹn: Tháo nắp, đổ sạch, tráng nước và để khô. Xếp đứng, chèn đệm chống va đập.\n"
            "- Mảnh vỡ: Dùng găng tay/kẹp (không nhặt tay trần), bọc kỹ bằng giấy dày hoặc hộp cứng, dán nhãn \"Thủy tinh vỡ\" và bỏ theo quy định.\n"
            "Lưu ý: Nguy cơ cao gây cắt, đâm khi vận chuyển. Không bỏ mảnh vỡ trần vào túi mỏng; không trộn chai đựng hóa chất nguy hại (thuốc BVTV, axit, dầu mỡ công nghiệp) với chai thực phẩm."
        ),
    ),
    (
        "trash",
        "Rác hỗn hợp / Bao bì thực phẩm (hộp đồ ăn mang đi, vỏ snack)",
        "khong_tai_che",
        "Đen",
        "Vỏ snack là màng ghép nhiều lớp (nhựa, mực in, nhôm) nên rất khó tái chế tại các cơ sở thông thường. Hộp xốp và bao bì dính dầu mỡ cũng khó làm sạch, dễ gây nhiễm bẩn nguyên liệu tái chế.",
        (
            "Phân loại: Vỏ snack màng ghép, hộp xốp, bao bì dính dầu mỡ → Rác còn lại (trừ khi có điểm thu hồi chuyên biệt) | Hộp nhựa/giấy sạch, khô → Tái chế (tùy địa phương)\n"
            "Cách xử lý:\n"
            "- Đổ sạch thức ăn thừa vào nhóm rác hữu cơ.\n"
            "- Hộp xốp, bao bì dính dầu mỡ: không rửa tốn nước, bỏ thẳng vào rác còn lại.\n"
            "- Vỏ snack màng ghép: gấp gọn, bỏ vào rác còn lại (hoặc điểm thu hồi riêng nếu có).\n"
            "- Hộp nhựa/giấy sạch: rửa ráo, tháo nắp/nhãn và phân loại theo nhóm tương ứng.\n"
            "Lưu ý: Không phải cứ làm từ \"nhựa\" hay \"giấy\" là tái chế được—tránh trộn màng ghép, đồ dính dầu vào thùng tái chế. Không đốt vỏ snack, hộp xốp tại nhà và ưu tiên hạn chế dùng đồ một lần."
        ),
    ),
]

db = SessionLocal()
try:
    have_ranks = {r.name for r in db.query(Rank).all()}
    for name, pts in RANKS:
        if name not in have_ranks:
            db.add(Rank(name=name, min_points=pts))

    added, updated = [], []
    for code, name, group, bin_color, description, guide_text in WASTE:
        wt = db.query(WasteType).filter(WasteType.code == code).first()
        if wt is None:
            wt = WasteType(
                code=code,
                name_vi=name,
                group_name=group,
                description=description,
            )
            wt.guide = DisposalGuide(bin_color=bin_color, instructions=guide_text)
            db.add(wt)
            added.append(code)
        else:
            wt.name_vi = name
            wt.group_name = group
            wt.description = description
            if wt.guide:
                wt.guide.bin_color = bin_color
                wt.guide.instructions = guide_text
            else:
                wt.guide = DisposalGuide(bin_color=bin_color, instructions=guide_text)
            updated.append(code)

    # Xóa mục mẫu "organic" (không có trong model và file tài liệu) nếu chưa phát sinh lịch sử quét
    organic = db.query(WasteType).filter(WasteType.code == "organic").first()
    if organic:
        used = db.query(ScanHistory).filter(ScanHistory.waste_type_id == organic.id).first()
        if not used:
            if organic.guide:
                db.delete(organic.guide)
            db.delete(organic)

    db.commit()
    print("Đã nạp/cập nhật dữ liệu thư viện rác.")
    print("Loại rác thêm mới:", added or "không có")
    print("Loại rác đã cập nhật:", updated or "không có")
finally:
    db.close()
