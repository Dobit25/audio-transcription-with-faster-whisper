import os
import json
import time
import random
import numpy as np
import pandas as pd
import torch
import subprocess  # <-- THAY THẾ cho '!'
import google.generativeai as genai
from google.generativeai.types import GenerationConfig
from faster_whisper import WhisperModel

# -----------------------------------------------
# SET SEED VÀ CÁC BIẾN TOÀN CỤC
# -----------------------------------------------

SEED_VALUE = 42
torch.manual_seed(SEED_VALUE)
np.random.seed(SEED_VALUE)
random.seed(SEED_VALUE)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(SEED_VALUE)

# -----------------------------------------------
# KHỞI TẠO GEMINI (CHẠY 1 LẦN)
# -----------------------------------------------

# PROMPT ĐÃ RÚT GỌN (Lựa chọn 1)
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

# Biến toàn cục cho model
gemini_model_global = None
gemini_config_global = None

# -----------------------------------------------
# UTILS
# -----------------------------------------------

def initialize_gemini():
    """
    Đọc API key từ biến môi trường và khởi tạo model Gemini.
    """
    global gemini_model_global, gemini_config_global
    try:
        # THAY ĐỔI QUAN TRỌNG: Đọc từ Biến môi trường
        api_key = os.environ.get('GOOGLE_API_KEY')
        if not api_key:
            print("LỖI: Biến môi trường 'GOOGLE_API_KEY' không được tìm thấy.")
            print("Hãy chạy 'export GOOGLE_API_KEY=your_key_here' trước khi chạy script.")
            return False
            
        genai.configure(api_key=api_key)

        gemini_model_global = genai.GenerativeModel(
            model_name="gemini-2.0-flash",
            system_instruction=SYSTEM_PROMPT
        )
        gemini_config_global = GenerationConfig(
            response_mime_type="application/json",
            response_schema=output_schema
        )
        print("Gemini model và config đã được khởi tạo.")
        return True
        
    except Exception as e:
        print(f"LỖI: Không thể khởi tạo Gemini: {e}")
        return False


def extract_products_with_gemini(transcript_text, max_retries=3):
    """
    Gửi văn bản đến Gemini, sử dụng model và config toàn cục.
    Bao gồm cơ chế tự động thử lại (retry) khi gặp lỗi 429.
    """
    if not transcript_text:
        print("Input text is empty, skipping API call.")
        return None
        
    if not gemini_model_global or not gemini_config_global:
        print("LỖI: Model Gemini chưa được khởi tạo.")
        return None

    wait_time = 5 # Thời gian chờ ban đầu
    
    for attempt in range(max_retries):
        try:
            response = gemini_model_global.generate_content(
                transcript_text,
                generation_config=gemini_config_global
            )
            parsed_data = json.loads(response.text)
            return parsed_data # Thành công

        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                print(f"WARNING: Rate Limit (429). Chờ {wait_time}s... (Lần {attempt + 1})")
                time.sleep(wait_time)
                wait_time *= 2
            else:
                print(f"ERROR while calling Gemini API (không thể phục hồi): {e}")
                if "response" in locals():
                    print(f"Returned content: {response.text}")
                return None
    return None


def save_to_excel(data, excel_path):
    """
    Lưu dữ liệu DataFrame ra file Excel.
    """
    if not data:
        print("Không có dữ liệu để lưu ra Excel.")
        return

    try:
        # 1. Tạo DataFrame từ dữ liệu JSON
        df = pd.DataFrame(data)

        # 2. Định nghĩa danh sách các Key trong JSON theo đúng thứ tự mong muốn xuất hiện trong Excel
        # (Các key này phải khớp chính xác với output_schema đã định nghĩa)
        json_keys_ordered = [
            "stt", 
            "so_thu_tu_don_hang",
            "ma_nhan_vien_kinh_doanh",
            "ten_nhan_vien_kinh_doanh",
            "ma_tu_sinh_dai_ly_mua",
            "Ten_dai_ly_mua",
            "ma_tu_sinh_dai_ly_ban",
            "Ten_dai_ly_ban",
            "Ngay_dat_hang",
            "Ngay_giao_hang",
            "Ghi_chu",
            "sua_gia_ban",
            "chiet_khau_tong_don_hang",
            "ma_san_pham",
            "Ten_san_pham",
            "Ma_don_vi_tinh",
            "La_san_pham",
            "So_luong",
            "Gia_ban"
        ]

        # 3. Định nghĩa Mapping để đổi tên Key (JSON) -> Header (Excel tiếng Việt)
        column_mapping = {
            "stt": "stt",
            "so_thu_tu_don_hang": "Số thứ tự đơn hàng",
            "ma_nhan_vien_kinh_doanh": "Mã nhân viên kinh doanh",
            "ten_nhan_vien_kinh_doanh": "Tên nhân viên kinh doanh",
            "ma_tu_sinh_dai_ly_mua": "Mã tự sinh đại lý mua",
            "Ten_dai_ly_mua": "Tên đại lý mua",
            "ma_tu_sinh_dai_ly_ban": "Mã tự sinh đại lý bán *",
            "Ten_dai_ly_ban": "Tên đại lý bán",
            "Ngay_dat_hang": "Ngày đặt hàng *",
            "Ngay_giao_hang": "Ngày giao hàng",
            "Ghi_chu": "Ghi chú",
            "sua_gia_ban": "Sửa giá bán *",
            "chiet_khau_tong_don_hang": "Chiết khấu tổng đơn hàng (%)",
            "ma_san_pham": "Mã sản phẩm",
            "Ten_san_pham": "Tên sản phẩm*",
            "Ma_don_vi_tinh": "Mã đơn vị tính *",
            "La_san_pham": "Là sản phẩm? *",
            "So_luong": "Số lượng",
            "Gia_ban": "Giá bán (bao gồm VAT)"
        }

        # 4. Sắp xếp lại cột và điền khuyết thiếu
        # .reindex sẽ đảm bảo DF có đúng các cột trong json_keys_ordered,
        # nếu JSON thiếu cột nào thì nó tự điền NaN (trống) chứ không báo lỗi.
        df = df.reindex(columns=json_keys_ordered)

        # 5. Đổi tên cột sang tiếng Việt
        df = df.rename(columns=column_mapping)

        # 6. Lưu ra file Excel
        df.to_excel(excel_path, index=False)
        print(f"Excel file saved successfully!\nFilepath: {excel_path}")
    except Exception as e:
        print(f"ERROR while saving Excel file: {e}")


def load_whisper_model(model_size):
    """
    Tải model Whisper (đã tối ưu).
    """
    device = "cuda" if torch.cuda.is_available() else "cpu"
    compute_type = "float16" if device == "cuda" else "default"
    
    print(f"Đang tải Whisper model '{model_size}' (device: {device}, compute: {compute_type})...")
    try:
        model = WhisperModel(model_size, device=device, compute_type=compute_type)
        print("Whisper model loaded.")
        return model
    except Exception as e:
        print(f"LỖI khi tải model Whisper: {e}")
        return None

def get_audio_duration(audio_path):
    """
    THAY THẾ cho !ffprobe: Dùng subprocess để lấy thời lượng audio.
    """
    try:
        cmd = [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            audio_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        probe_data = json.loads(result.stdout)
        return float(probe_data['format']['duration'])
    except FileNotFoundError:
        print("LỖI: Lệnh 'ffprobe' không tìm thấy. Hãy đảm bảo FFmpeg đã được cài đặt.")
        return None
    except Exception as e:
        print(f"WARNING: Không thể lấy thời lượng audio: {e}")
        return None

# -----------------------------------------------
# HÀM XỬ LÝ CHÍNH
# -----------------------------------------------

def process_single_file(whisper_model, audio_path, excel_output_path):
    """
    Chạy toàn bộ pipeline cho 1 file audio.
    """
    print("-" * 50)
    print(f"Bắt đầu xử lý file: {audio_path}")
    total_start_time = time.time()

    # Tạo thư mục output nếu chưa có
    try:
        TRANSCRIPT_PATH = os.path.dirname(excel_output_path)
        os.makedirs(TRANSCRIPT_PATH, exist_ok=True)
    except Exception as e:
        print(f"Lỗi khi tạo thư mục: {e}")
        return

    # Lấy thời lượng (tùy chọn)
    # audio_duration = get_audio_duration(audio_path)
    # if audio_duration:
    #     print(f"Audio duration: {audio_duration:.2f}s")

    # ----- PHASE 1: WHISPER (từ model "small") -----
    phase1_start = time.time()
    try:
        segments, info = whisper_model.transcribe(
            audio_path,
            language="vi",
            vad_filter=True,
            word_timestamps=True,
            condition_on_previous_text=False,
            beam_size=5,
            temperature=0,
        )
        segments_list = list(segments)
        phase1_end = time.time()
        print(f"phase 1 (Whisper): {(phase1_end - phase1_start):.3f} sec")
    except Exception as e:
        print(f"LỖI trong Phase 1 (Whisper): {e}")
        return

    # ----- BỎ HOÀN TOÀN PHASE 1B (GHI JSON) -----

    # ----- PHASE 2: GEMINI (từ bộ nhớ) -----
    phase2_start = time.time()

    # TẠO TEXT TRỰC TIẾP TỪ BỘ NHỚ
    transcript_text = " ".join([segment.text.strip() for segment in segments_list])

    if transcript_text:
        extracted_data = extract_products_with_gemini(transcript_text)
        if extracted_data:
            save_to_excel(extracted_data, excel_output_path)
        else:
            print("Gemini API call failed or returned no data.")
    else:
        print("Whisper returned an empty transcript.")

    phase2_end = time.time()
    print(f"phase 2 (Gemini + Excel): {(phase2_end - phase2_start):.3f} sec")

    total_end_time = time.time()
    print(f"** Total processed time: {(total_end_time - total_start_time):.3f} sec **")
    print("-" * 50)


# -----------------------------------------------
# ĐIỂM BẮT ĐẦU CHẠY SCRIPT
# -----------------------------------------------

if __name__ == "__main__":
    # --- PATH ---
    AUDIO_FILE = "sample_audio/2.wav" 
    EXCEL_OUTPUT = "transcripts/2_wav_gemini_order.xlsx"

    # 1. Khởi tạo whisper + gemini
    whisper_model = load_whisper_model(model_size="medium")
    gemini_ready = initialize_gemini()
    
    # 2. main 
    if whisper_model and gemini_ready:
        process_single_file(whisper_model, AUDIO_FILE, EXCEL_OUTPUT)
    else:
        print("LỖI: Không thể khởi tạo model, script bị dừng.")
