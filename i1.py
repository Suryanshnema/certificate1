import streamlit as st
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import io
import zipfile

st.title("🎓 Innobimb Certificate Generator")

uploaded_file = st.file_uploader("1. Upload Excel file (Column: 'Name')", type=["xlsx"])
template_file = st.file_uploader("2. Upload Certificate Template", type=["png", "jpg", "jpeg"])

if uploaded_file and template_file:
    df = pd.read_excel(uploaded_file)
    template_original = Image.open(template_file).convert("RGB")
    
    # Starting ID as requested
    start_cert_id = 25087
    
    def get_font(size):
        try:
            # Try loading Bold Arial for the name
            return ImageFont.truetype("arialbd.ttf", size)
        except:
            return ImageFont.load_default()

    zip_buffer = io.BytesIO()

    if st.button("Generate Certificates"):
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
            for index, row in df.iterrows():
                # Format name: "Aadrika Dubey"
                name = str(row["Name"]).strip()
                cert_id = f"IBI-{start_cert_id + index}"
                
                cert = template_original.copy()
                draw = ImageDraw.Draw(cert)
                img_w, img_h = cert.size

                # ---------------------------------------------------------
                # 1. CERTIFICATE ID (Top Left)
                # Positioned in the very top-left black/orange corner area
                # ---------------------------------------------------------
                id_font = get_font(18)
                draw.text((35, 15), f"Certificate ID: {cert_id}", fill="white", font=id_font)

                # ---------------------------------------------------------
                # 2. STUDENT NAME (Properly Positioned)
                # Adjusted to ~580 to sit BELOW "This is to certify that"
                # ---------------------------------------------------------
                name_y_position = 585  # Moved down from 400 to avoid overlap
                
                # Adjust font size for long names
                font_size = 70
                if len(name) > 20:
                    font_size = 50
                
                name_font = get_font(font_size)

                # Draw name (Centered horizontally)
                draw.text(
                    (img_w // 2, name_y_position),
                    name,
                    fill="black",
                    font=name_font,
                    anchor="mm"
                )

                # ---------------------------------------------------------
                # SAVE PROCESS
                # ---------------------------------------------------------
                pdf_bytes = io.BytesIO()
                cert.save(pdf_bytes, format="PDF")
                zip_file.writestr(f"{name}_{cert_id}.pdf", pdf_bytes.getvalue())

        zip_buffer.seek(0)
        st.success(f"✅ Successfully generated {len(df)} certificates!")
        st.download_button(
            label="📥 Download All Certificates",
            data=zip_buffer,
            file_name="Innobimb_Certificates.zip",
            mime="application/zip"
        )