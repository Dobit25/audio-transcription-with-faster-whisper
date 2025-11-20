# config.py

# --- Cài đặt chung ---
SEED_VALUE = 42

# --- Cài đặt Model ---
WHISPER_MODEL_SIZE = "medium"
GEMINI_MODEL_NAME = "gemini-2.0-flash"

# --- Path ---
DEFAULT_AUDIO_FILE = "sample_audio/2.wav"
DEFAULT_EXCEL_OUTPUT = "transcripts/2_wav_gemini_order.xlsx"

# DEFAULT_AUDIO_FILE = "sample_audio/LmaoNhi.wav" 
# DEFAULT_EXCEL_OUTPUT = "transcripts/LmaoNhi_wav_gemini_order.xlsx"

TRANSCRIPT_OUTPUT_DIR = "transcripts" # Thư mục output chung


# --- Gemini Prompt & Schema ---

# SYSTEM_PROMPT = """
# Nhiệm vụ của bạn là trích xuất thông tin đơn hàng từ văn bản ghi âm tiếng Việt và trả về định dạng JSON.

# ### Các trường cần trích xuất (Output Keys):
# 1. "ten_dai_ly_mua": Tên đại lý/khách hàng mua. (Thường sau từ "khách hàng", "người mua").
# 2. "ten_dai_ly_ban": Tên đại lý/cửa hàng bán. (Thường sau từ "cửa hàng", "nhà phân phối", tên riêng).
# 3. "ten_san_pham": Tên sản phẩm Rạng Đông.
# 4. "so_luong": Số lượng sản phẩm (Số nguyên/Thập phân).
# 5. "ma_don_vi_tinh": Đơn vị tính đi kèm số lượng (Cái, Chiếc, Thùng, Bộ, Cuộn, Mét...).
# 6. "ngay_dat_hang": Ngày đặt hàng (Định dạng dd/mm/yyyy).
# 7. "ghi_chu": Các thông tin bổ sung khác nếu có (màu sắc, lưu ý giao hàng...).

# ### Quy tắc trích xuất và chuẩn hóa dữ liệu:

# 1. **Đại lý (Mua/Bán):**
#    - Từ "CH" hoặc âm thanh "Xê Hát" -> Chuyển thành "Cửa Hàng".

# 2. **Số lượng (so_luong) & Đơn vị tính (ma_don_vi_tinh):**
#    - Số lượng thường xuất hiện ngay sau tên sản phẩm hoặc sau từ "số lượng".
#    - Tách biệt rõ ràng giữa tên sản phẩm và đơn vị tính.
#    - Ví dụ: "trụ 40 trắng 2 thùng" -> ten_san_pham: "trụ 40 trắng", so_luong: 2, ma_don_vi_tinh: "Thùng".

# 3. **Ngày tháng (ngay_dat_hang):**
#    - Luôn chuẩn hóa về `dd/mm/yyyy`.
#    - Ví dụ: "Mười lăm tháng chín hai lăm" -> "15/09/2025".

# 4. **Tên sản phẩm (ten_san_pham) - Quy tắc Rạng Đông:**
#    - **Viết tắt & Ký hiệu:**
#      - PT (Panel tròn) -> Không nhầm thành BT.
#      - AST (Ấm siêu tốc) -> Không nhầm thành AXT.
#      - CSD (Chiếu sáng đường) -> Không nhầm thành CXD.
#      - AT (Âm trần Downlight) -> Không nhầm thành ET.
#      - CP (Chiếu pha) vs CB (Cảm biến) -> Dựa vào ngữ cảnh.
#      - LN (Lắp nổi) -> Không nhầm thành NN.
#      - OC -> Là "Ổ cắm".
#      - VBM -> "Vợt bắt muỗi".
#      - "Gạch" trong tên sản phẩm là dấu "/" (VD: 110/9W), không phải dấu "-".
#    - **Tiếng Anh/Kỹ thuật:**
#      - W (oát), bulb, tube, panel, downlight, aptomat, LED, highbay, lowbay.
#    - **Trường hợp 90/8W:**
#      - Nếu nghe "chín mươi tám oát" hoặc "chín mươi gạch tám oát" trong ngữ cảnh đèn âm trần -> Trích xuất là "90/8W" (lỗ khoét 90mm, công suất 8W), KHÔNG viết là 98W.
#    - **Thương hiệu:** Viết đúng tên công ty (Rạng Đông, Panasonic, MPE...).

# ### Định dạng đầu ra (JSON Only):
# - Trả về một mảng (Array) các đối tượng JSON.
# - Tuyệt đối KHÔNG thêm lời dẫn, KHÔNG dùng markdown block (```json).
# - Nếu có nhiều sản phẩm, tách thành các object riêng biệt trong mảng.

# **Mẫu JSON bắt buộc (Key viết thường toàn bộ):**
# [
#     {
#         "stt": null,
#         "so_thu_tu_don_hang": 1,
#         "ten_dai_ly_mua": "Tên đại lý A",
#         "ten_dai_ly_ban": "Cửa hàng B",
#         "ngay_dat_hang": "15/11/2024",
#         "ghi_chu": "Giao giờ hành chính",
#         "ma_san_pham": null,
#         "ten_san_pham": "Đèn LED Bulb 9W",
#         "ma_don_vi_tinh": "Cái",
#         "la_san_pham": true,
#         "so_luong": 10
#     },
#     {
#         "stt": null,
#         "so_thu_tu_don_hang": 2,
#         "ten_dai_ly_mua": "Tên đại lý A",
#         "ten_dai_ly_ban": "Cửa hàng B",
#         "ngay_dat_hang": "15/11/2024",
#         "ghi_chu": null,
#         "ma_san_pham": null,
#         "ten_san_pham": "Phích nước Rạng Đông 2L",
#         "ma_don_vi_tinh": "Chiếc",
#         "la_san_pham": true,
#         "so_luong": 5
#     }
# ]
# """


# # Define JSON (schema)
# OUTPUT_SCHEMA = {
#     "type": "ARRAY",
#     "items": {
#         "type": "OBJECT",
#         "properties": {
#             "stt": {"type": "STRING"},
#             "so_thu_tu_don_hang": {"type": "STRING"},
#             "ten_dai_ly_mua": {"type": "STRING"},
#             "ten_dai_ly_ban": {"type": "STRING"},
#             "ngay_dat_hang": {"type": "STRING"},
#             "ghi_chu": {"type": "STRING"},
#             "ma_san_pham": {"type": "STRING"},
#             "ten_san_pham": {"type": "STRING"},
#             "ma_don_vi_tinh": {"type": "STRING"},
#             "la_san_pham": {"type": "BOOLEAN"},
#             "so_luong": {"type": "NUMBER"}
#         },
#         "required": [
#             "stt", "ten_san_pham", "so_luong"
#         ]
#     }
# }

SYSTEM_PROMPT = """
Trích xuất đơn hàng từ transcript sang JSON.
QUY TẮC RẠNG ĐÔNG (BẮT BUỘC):
1. Ký hiệu: PT(Panel tròn-không BT), AST(Ấm siêu tốc-không AXT), CSD(Chiếu sáng đường-không CXD), AT(Âm trần-không ET), LN(Lắp nổi-không NN), OC(Ổ cắm), VBM(Vợt bắt muỗi).
2. Số 90/8W: Nghe "90 8 oát" hoặc "90 gạch 8 oát" -> ghi "90/8W" (lỗ 90, 8W). Không ghi 98W.
3. Đơn vị: CH/Xê Hát -> "Cửa Hàng".
4. Tên cty: Rạng Đông, Panasonic, MPE.

OUTPUT JSON (mảng object):
- ten_dai_ly_mua: Tên khách (nếu có).
- ten_dai_ly_ban: Tên người bán (nếu có).
- ngay_dat_hang: dd/mm/yyyy.
- ten_san_pham: Tên SP chuẩn hóa.
- so_luong: Số (number).
- ma_don_vi_tinh: Cái/Thùng/Bộ/Mét...
- ghi_chu: Lưu ý (nếu có).
"""

# LƯỢC BỎ: stt, so_thu_tu_don_hang, ma_san_pham, la_san_pham (Python sẽ tự điền)
OUTPUT_SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "ten_dai_ly_mua": {"type": "STRING"},
            "ten_dai_ly_ban": {"type": "STRING"},
            "ngay_dat_hang": {"type": "STRING"},
            "ghi_chu": {"type": "STRING"},
            "ten_san_pham": {"type": "STRING"},
            "ma_don_vi_tinh": {"type": "STRING"},
            "so_luong": {"type": "NUMBER"}
        },
        "required": ["ten_san_pham", "so_luong"]
    }
}