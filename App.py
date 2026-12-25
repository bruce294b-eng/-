import io
import zipfile
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
import streamlit as st

# 設定網頁基本資訊與寬螢幕版面
st.set_page_config(
    page_title="PixelCraft Studio - 自動化修圖與風格濾鏡工作坊",
    page_icon="🎨",
    layout="wide",
)


# 核心影像處理函式
def apply_filters(
    img, brightness, contrast, saturation, sharpness, filter_type, watermark_text
):
  # 確保圖片為 RGB 模式以便進行濾鏡運算
  processed = img.convert("RGB")

  # 1. 基礎光影與色彩微調
  processed = ImageEnhance.Brightness(processed).enhance(brightness)
  processed = ImageEnhance.Contrast(processed).enhance(contrast)
  processed = ImageEnhance.Color(processed).enhance(saturation)
  processed = ImageEnhance.Sharpness(processed).enhance(sharpness)

  # 2. 藝術風格濾鏡套用
  if filter_type == "經典黑白 (Grayscale)":
    processed = ImageOps.grayscale(processed).convert("RGB")
  elif filter_type == "復古懷舊 (Sepia)":
    gray = ImageOps.grayscale(processed)
    processed = ImageOps.colorize(gray, black="#2b1b0e", white="#f5e6d3")
  elif filter_type == "手繪素描 (Contour)":
    processed = processed.filter(ImageFilter.CONTOUR)
  elif filter_type == "柔和景深模糊 (Gaussian Blur)":
    processed = processed.filter(ImageFilter.GaussianBlur(radius=3))
  elif filter_type == "底片負片效果 (Invert)":
    processed = ImageOps.invert(processed)

  # 3. 加入自訂浮水印（若使用者有輸入文字）
  if watermark_text.strip():
    draw = ImageDraw.Draw(processed)
    width, height = processed.size
    # 動態計算字體大小與右下角座標
    font_size = max(16, int(min(width, height) * 0.04))
    try:
      font = ImageFont.truetype("arial.ttf", font_size)
    except IOError:
      font = ImageFont.load_default()

    # 計算文字邊界框以對齊右下角
    bbox = draw.textbbox((0, 0), watermark_text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = width - text_w - int(width * 0.03)
    y = height - text_h - int(height * 0.03)

    # 繪製半透明黑色陰影與白色文字，確保在任何背景都清晰
    draw.text((x + 2, y + 2), watermark_text, font=font, fill=(0, 0, 0))
    draw.text((x, y), watermark_text, font=font, fill=(255, 255, 255))

  return processed


# --- 網頁主標題 ---
st.title("🎨 PixelCraft Studio：自動化修圖與風格濾鏡工作坊")
st.markdown(
    "透過 Python 影像處理演算法，提供**即時參數調色**、**藝術風格轉換**與**多圖批次自動化輸出**的一站式網頁工具。"
)
st.divider()

# --- 側邊欄：參數控制中心 ---
with st.sidebar:
  st.header("🎛️ 影像參數與濾鏡控制台")

  st.subheader("1. 基礎光影調整")
  brightness = st.slider("亮度 (Brightness)", 0.2, 2.0, 1.0, 0.05)
  contrast = st.slider("對比度 (Contrast)", 0.2, 2.0, 1.0, 0.05)
  saturation = st.slider("色彩飽和度 (Saturation)", 0.0, 2.0, 1.0, 0.05)
  sharpness = st.slider("銳利度 (Sharpness)", 0.0, 3.0, 1.0, 0.1)

  st.subheader("2. 藝術風格濾鏡")
  filter_type = st.selectbox(
      "選擇預設風格",
      [
          "無濾鏡 (Original)",
          "經典黑白 (Grayscale)",
          "復古懷舊 (Sepia)",
          "手繪素描 (Contour)",
          "柔和景深模糊 (Gaussian Blur)",
          "底片負片效果 (Invert)",
      ],
  )

  st.subheader("3. 自動化浮水印與縮放")
  watermark_text = st.text_input(
      "輸入版權浮水印文字（選填）", placeholder="例如：© 2026 My Portfolio"
  )
  resize_ratio = st.slider("輸出圖片縮放比例 (%)", 10, 100, 100, 10)

# --- 主畫面：雙分頁設計（單張精修 vs 批次自動化） ---
tab1, tab2 = st.tabs(["🖼️ 單張即時精修預覽", "⚡ 多圖批次自動化處理"])

# 分頁一：單張圖片即時對比
with tab1:
  uploaded_file = st.file_uploader(
      "請上傳一張圖片進行即時修圖 (支援 JPG, PNG, WEBP)",
      type=["jpg", "jpeg", "png", "webp"],
  )

  if uploaded_file is not None:
    original_img = Image.open(uploaded_file)

    # 套用所有修圖與縮放設定
    edited_img = apply_filters(
        original_img,
        brightness,
        contrast,
        saturation,
        sharpness,
        filter_type,
        watermark_text,
    )
    if resize_ratio != 100:
      new_w = int(edited_img.width * (resize_ratio / 100))
      new_h = int(edited_img.height * (resize_ratio / 100))
      edited_img = edited_img.resize((new_w, new_h), Image.Resampling.LANCZOS)

    # 並排顯示修圖前後對比
    col1, col2 = st.columns(2)
    with col1:
      st.subheader("原始圖片")
      st.image(original_img, use_container_width=True)
      st.caption(f"原始尺寸：{original_img.width} x {original_img.height} px")

    with col2:
      st.subheader("修圖後即時預覽")
      st.image(edited_img, use_container_width=True)
      st.caption(f"輸出尺寸：{edited_img.width} x {edited_img.height} px")

    # 提供下載按鈕
    buf = io.BytesIO()
    edited_img.save(buf, format="PNG")
    st.download_button(
        label="📥 下載修圖完成的高畫質圖片 (PNG)",
        data=buf.getvalue(),
        file_name=f"edited_{uploaded_file.name.split('.')[0]}.png",
        mime="image/png",
        type="primary",
    )
  else:
    st.info(
        "👈 請先從上方上傳一張圖片，即可透過左側控制台進行即時濾鏡與光影調整！"
    )

# 分頁二：多圖批次處理並打包 ZIP
with tab2:
  st.markdown(
      "一次上傳多張照片，系統將自動套用**左側控制台的所有濾鏡、縮放比例與浮水印設定**，並打包成 ZIP 檔案供一鍵下載。"
  )
  batch_files = st.file_uploader(
      "批次上傳多張圖片",
      type=["jpg", "jpeg", "png", "webp"],
      accept_multiple_files=True,
  )

  if batch_files:
    if st.button(
        f"🚀 開始批次處理這 {len(batch_files)} 張圖片", type="primary"
    ):
      zip_buffer = io.BytesIO()
      progress_bar = st.progress(0)

      with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for idx, file in enumerate(batch_files):
          img = Image.open(file)
          res_img = apply_filters(
              img,
              brightness,
              contrast,
              saturation,
              sharpness,
              filter_type,
              watermark_text,
          )
          if resize_ratio != 100:
            new_w = int(res_img.width * (resize_ratio / 100))
            new_h = int(res_img.height * (resize_ratio / 100))
            res_img = res_img.resize((new_w, new_h), Image.Resampling.LANCZOS)

          img_bytes = io.BytesIO()
          res_img.save(img_bytes, format="PNG")
          zip_file.writestr(
              f"batch_{idx+1}_{file.name.split('.')[0]}.png",
              img_bytes.getvalue(),
          )
          progress_bar.progress((idx + 1) / len(batch_files))

      st.success("✅ 所有圖片已全數處理完成！")
      st.download_button(
          label="📦 下載所有處理完成的圖片壓縮包 (ZIP)",
          data=zip_buffer.getvalue(),
          file_name="PixelCraft_Batch_Output.zip",
          mime="application/zip",
      )