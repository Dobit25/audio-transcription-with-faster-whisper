# config.py

# --- Cài đặt chung ---
SEED_VALUE = 42

# --- Cài đặt Model ---
WHISPER_MODEL_SIZE = "medium"
GEMINI_MODEL_NAME = "gemini-2.0-flash"

# --- Path ---
DEFAULT_AUDIO_FILE = "sample_audio/2.wav"
DEFAULT_EXCEL_OUTPUT = "transcripts/2_wav_gemini_order.xlsx"
TRANSCRIPT_OUTPUT_DIR = "transcripts" # Thư mục output chung


# --- Gemini Prompt & Schema ---

SYSTEM_PROMPT = """
Nhiệm vụ của bạn là trích xuất các thông tin sau từ đầu vào là file ghi âm đơn hàng Tiếng Việt.  
        ### Các trường cần trích xuất:
        1. "Người mua (buyer)": Tên của đại lý mua hàng. Thường xuất hiện sau các cụm như "tên người mua hàng", "khách hàng".
        2. "Người bán (seller)": Tên của đại lý bán hàng. Thường xuất hiện sau các cụm từ như "cửa hàng", "nhà phân phối" và thường là tên riêng tiếng Việt.
        3. "Tên sản phẩm (product_name)": Tên sản phẩm được đặt mua.
        4. "Số lượng (quantity)": Số lượng sản phẩm được đặt.
        5. "Ngày đặt hàng (order_date)": Ngày đặt hàng.

        ### Lưu ý trường "buyer" và trường "seller":
        - Từ cửa hàng có thể được viết tắt là CH trong hóa đơn và được ghi âm là "Xê Hát". Chú ý chuyển đổi lại thành "Cửa Hàng".
        ### lưu ý đặc biệt trường "quantity" (số lượng sản phẩm):
        - Trường "quantity" (số lượng sản phẩm) là trường bắt buộc phải có trong đơn hàng. Trường có thể được đọc theo nhiều cách khác nhau:
            - đi sau từ khóa như "số lượng".
            - hoặc ngắt nghỉ sau khi đọc xong tên sản phẩm.
        - Theo thói quen, khách hàng thường đọc số lượng sản phẩm đi cùng đơn vị tính. 
        Lưu ý các đơn vị tính cố định sau của Rạng Đông ghi đọc tên sản phẩm để phát hiện và tách ra số lượng cho đúng: Mét, Bộ, Cuộn, Chiếc, Thùng, Cái
        ví dụ "trụ 40 trắng 2 thùng" thì số lượng là "2", đơn vị tính là "thùng" và tên sản phẩm là "trụ 40 trắng". 
        - Luôn cố bắt bằng được số lượng của 1 sản phẩm (nó thường xuất hiện ngay sau khi đọc xong tên sản phẩm).
        ### lưu ý trường "order_date":
        - Có rất nhiều cách đọc ngày tháng trong tiếng Việt ví dụ "Mười lăm tháng chín hai lăm" cho 15/09/2025. 
        Hãy suy luận hợp lý và chuẩn hóa giá trị ngày về định dạng `dd/mm/yyyy` (dinh dạng ngày tháng năm như 15/09/2025). 
        ### lưu ý đặc biệt trường "product_name" (tên sản phẩm):
        - Các sản phẩm của Rạng Đông là các sản phẩm chiếu sáng, thiết bị điện (aptomat, đèn LED, dây cáp, ổ cắm) và phích, quạt.
        - Người đọc thường xuyên sử dụng ký hiệu viết tắt đặc biệt để đọc tên các sản phẩm, các ký tự này nằm trong phần mã sản phẩm của tên sản phẩm. Chú ý các từ sau hay nhầm lẫn:
            - PT (Panel tròn) (hay nhầm PT thành BT, không tồn tại từ BT trong tên sản phẩm Rạng Đông)
            - Hay nhầm phát âm S (sờ nặng) và X (sờ nhẹ) trong các sản phẩm AST (ấm siêu tốc) thành AXT, CSD (Chiếu sáng đường) thành CXD. 
            Dựa vào ngữ cảnh của sản phẩm Rạng Đông chỉ có sản phẩm AST và CSD, hãy viết đúng tên sản phẩm.
            - Hay nhầm phát âm A và E ở tiếng địa phương ví dụ AT (đèn âm trần Downlight) thành ET. Rạng Đông chỉ có sản phẩm AT.
            - Hay nhầm phát âm B và P trong CP (đèn chiếu pha) và CB (cảm biến). Hãy dựa vào ngữ cảnh để suy luận và viết đúng tên sản phẩm.
            - Phát âm sai (ngọng) L và N trong sản phẩm ốp trần LN (Lắp nổi) thành NN. Rạng Đông chỉ có sản phẩm ốp trần LN.
            - OC (ổ cắm). Khi gặp sản phẩm ổ cắm, nhớ suy luận để dịch đúng phần viết tắt OC trong mã sản phẩm của sản phẩm ổ cắm.
        - Một số phát âm sản phẩm theo tiếng địa phương gây nhầm lẫn: phát âm vợt bắt muỗi (viết tắt VBM) không rõ (nghe giống vợt bắt mũi, vượt bắt mũi, etc).
        - trong tên sản phẩm của RĐ, nếu phát âm chữ "gạch" thì đó là ký hiệu gạch chéo "/" xuất hiện trong mã sản phẩm chứ không phải gạch ngang "-". Ví dụ đèn LED Downlight âm trần AT20 110/9W.
        - Trong tên sản phẩm Rạng Đông có một số từ tiếng Anh của thiết bị điện. Thường các từ này phát âm không chuẩn. Hãy dựa vào ngữ cảnh sản phẩm để suy đoán: 
        W(oát, chỉ công suất thiết bị), bulb (đèn tròn, trụ, DC (1 chiều), cảm biến (CB)), tube, panel, downlight (đèn), aptomat, LED, highbay (đèn nhà xưởng), lowbay.
        Hãy dựa vào ngữ cảnh để suy luận và viết đúng tên sản phẩm.
        - Trong tên sản phẩm của Rạng Đông, có 1 tình huống thường gặp là 90/8W để chỉ sản phẩm đèn LED Downlight âm trần công suất 8W và kích thước lỗ khoét trần 90mm.
        Người đọc thường đọc là "chín mươi chia tám oát" hoặc "chín mươi gạch tám oát" hoặc thậm chí đọc mà bỏ dấu gạch "chín mươi (nghỉ 1 chút) tám oát". Với trường hợp bỏ dấu gạch dễ gây nhầm lẫn thành 98W.
        Hãy suy luận hợp lý để trích xuất đúng chữ 90/8W.

        Do cách phát âm khác nhau, chú ý viết đúng lại tên công ty sản xuất trong tên sản phẩm (Rạng Đông, Panasonic, Điện Quang, MPE, vv).
        ### lưu ý chung:
        - Nếu có nhiều sản phẩm, hãy tạo các mục riêng biệt (`order_1`, `order_2`, v.v.). **Không** gộp nhiều sản phẩm vào một đơn hàng.
        - Chỉ trả về kết quả ở dạng JSON. **Không cung cấp bất kỳ lời giải thích hoặc bình luận nào.**  
        ### Định Dạng Kết Quả (JSON chuẩn):
        Mẫu JSON:
        [
        {
            "stt": null,
            "so_thu_tu_don_hang": 1,
            "ma_nhan_vien_kinh_doanh": null,
            "ten_nhan_vien_kinh_doanh": null,
            "ma_tu_sinh_dai_ly_mua": null,
            "Ten_dai_ly_mua": "...",
            "ma_tu_sinh_dai_ly_ban": null,
            "Ten_dai_ly_ban": "...",
            "Ngay_dat_hang": "dd/mm/yyyy",
            "Ngay_giao_hang": null,
            "Ghi_chu": "...",
            "sua_gia_ban": null,
            "chiet_khau_tong_don_hang": null,
            "ma_san_pham": null,
            "Ten_san_pham": "...",
            "Ma_don_vi_tinh": "...",
            "La_san_pham": "Bán",
            "So_luong": number,
            "Gia_ban": null
        },
        {
            "stt": null,
            "so_thu_tu_don_hang": 2,
            ... (Sản phẩm tiếp theo)
        }
        ]
        Đảm bảo rằng đầu ra là JSON hợp lệ và có thể phân tích cú pháp.

"""

# Define JSON (schema)
output_schema = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            # 1. Thông tin quản trị (Thường để null)
            "stt": {
                "type": "STRING",
                "description": "Số thứ tự file audio, để null"
            },
            "so_thu_tu_don_hang": {
                "type": "NUMBER",
                "description": "Số thứ tự dòng trong đơn hàng"
            },
            "ma_nhan_vien_kinh_doanh": {"type": "STRING"},
            "ten_nhan_vien_kinh_doanh": {"type": "STRING"},
            
            # 2. Thông tin Đại lý (Buyer/Seller)
            "ma_tu_sinh_dai_ly_mua": {"type": "STRING"},
            "Ten_dai_ly_mua": {
                "type": "STRING", 
                "description": "Tên người mua hàng trích xuất từ audio"
            },
            "ma_tu_sinh_dai_ly_ban": {"type": "STRING"},
            "Ten_dai_ly_ban": {
                "type": "STRING",
                "description": "Tên người bán/cửa hàng trích xuất từ audio"
            },
            
            # 3. Thời gian và Ghi chú
            "Ngay_dat_hang": {
                "type": "STRING", 
                "description": "Định dạng dd/mm/yyyy"
            },
            "Ngay_giao_hang": {"type": "STRING"},
            "Ghi_chu": {"type": "STRING"},
            
            # 4. Thông tin giá (Thường để null nếu audio không đọc)
            "sua_gia_ban": {"type": "STRING"},
            "chiet_khau_tong_don_hang": {"type": "NUMBER"},
            "Gia_ban": {"type": "NUMBER"},
            
            # 5. Thông tin sản phẩm (QUAN TRỌNG)
            "ma_san_pham": {"type": "STRING"},
            "Ten_san_pham": {
                "type": "STRING", 
                "description": "Tên sản phẩm Rạng Đông đã chuẩn hóa"
            },
            "Ma_don_vi_tinh": {
                "type": "STRING",
                "description": "Cái, Thùng, Bộ, Cuộn, Mét..."
            },
            "La_san_pham": {
                "type": "STRING",
                "enum": ["Bán", "Khuyến mại"],
                "description": "Mặc định là Bán, nếu tặng/mẫu thì là Khuyến mại"
            },
            "So_luong": {
                "type": "NUMBER",
                "description": "Số lượng sản phẩm"
            }
        },
        # Các trường bắt buộc phải trả về (dù giá trị là null)
        "required": [
            "so_thu_tu_don_hang", 
            "Ten_dai_ly_mua", 
            "Ten_dai_ly_ban", 
            "Ngay_dat_hang", 
            "Ten_san_pham", 
            "So_luong", 
            "Ma_don_vi_tinh", 
            "La_san_pham"
        ]
    }
}