# utils.py
# Chứa các hàm tiện ích

import os
import json
import random
import subprocess
import numpy as np
import pandas as pd
import torch

def set_seed(seed_value):
    """
    Cài đặt seed cho tất cả các thư viện để đảm bảo tính tái lập.
    """
    torch.manual_seed(seed_value)
    np.random.seed(seed_value)
    random.seed(seed_value)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed_value)
    print(f"Seed ({seed_value}) đã được cài đặt.")


def save_to_excel(data, excel_path):
    """
    Lưu Excel tối ưu tốc độ: AI chỉ trả dữ liệu lõi, Python tự điền các cột phụ.
    """
    if not data:
        print("Không có dữ liệu.")
        return

    try:
        # 1. Flatten JSON
        final_data = data
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, list):
                    final_data = value
                    break
            if isinstance(final_data, dict):
                final_data = [final_data]

        # 2. Tạo DataFrame từ dữ liệu lõi AI trả về
        df = pd.DataFrame(final_data)
        
        # [DEBUG]
        # print(f"[DEBUG] Columns từ Gemini: {df.columns.tolist()}")

        # 3. Chuẩn hóa tên cột
        df.columns = df.columns.str.lower()

        # --- TỐI ƯU HÓA: PYTHON TỰ TẠO CỘT THIẾU ---
        # Thay vì bắt AI sinh ra null, ta tự tạo cột null hoặc giá trị mặc định
        
        # Tự đánh số thứ tự đơn hàng (1, 2, 3...)
        if "so_thu_tu_don_hang" not in df.columns:
            df["so_thu_tu_don_hang"] = range(1, len(df) + 1)
            
        # Mặc định là sản phẩm
        if "la_san_pham" not in df.columns:
            df["la_san_pham"] = "Bán" # Hoặc True, tùy nhu cầu

        # Các cột AI không trả về thì để trống
        expected_cols = ["stt", "ma_san_pham", "ten_dai_ly_mua", "ten_dai_ly_ban", "ngay_dat_hang", "ghi_chu", "ma_don_vi_tinh"]
        for col in expected_cols:
            if col not in df.columns:
                df[col] = None # Tạo cột trống
        # -------------------------------------------

        # 4. Sắp xếp đúng thứ tự
        json_keys_ordered = [
            "stt", 
            "so_thu_tu_don_hang",
            "ten_dai_ly_mua",
            "ten_dai_ly_ban",
            "ngay_dat_hang",
            "ghi_chu", # Thêm ghi chú vào nếu muốn
            "ma_san_pham",
            "ten_san_pham",
            "ma_don_vi_tinh",
            "la_san_pham",
            "so_luong"
        ]

        # 5. Mapping
        column_mapping = {
            "stt": "stt",
            "so_thu_tu_don_hang": "Số thứ tự đơn hàng",
            "ten_dai_ly_mua": "Tên đại lý mua",
            "ten_dai_ly_ban": "Tên đại lý bán",
            "ngay_dat_hang": "Ngày đặt hàng *",
            "ghi_chu": "Ghi chú",
            "ma_san_pham": "Mã sản phẩm",
            "ten_san_pham": "Tên sản phẩm*",
            "ma_don_vi_tinh": "Mã đơn vị tính *",
            "la_san_pham": "Là sản phẩm? *",
            "so_luong": "Số lượng"
        }

        # 6. Reindex & Rename
        df = df.reindex(columns=json_keys_ordered)
        df = df.rename(columns=column_mapping)

        # 7. Lưu file
        df.to_excel(excel_path, index=False)
        print(f"Excel saved: {excel_path}")

    except Exception as e:
        print(f"ERROR saving Excel: {e}")
        # print("Raw data:", data)

def get_audio_duration(audio_path):
    """
    Dùng subprocess để lấy thời lượng audio.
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
