import os
import streamlit as st
import json
import io
import base64
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pydantic import BaseModel, Field
from typing import List, Optional

# Helper for font loading across platforms (Windows/Linux)
def get_font(size: int):
    font_candidates = [
        "arial.ttf", # Windows
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", # Linux (Streamlit Cloud)
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", # Linux
        "DejaVuSans.ttf"
    ]
    for font_path in font_candidates:
        try:
            return ImageFont.truetype(font_path, size=size)
        except:
            continue
    return ImageFont.load_default() # Fallback


# ==========================================
# 1. APP CONFIGURATION & CSS
# ==========================================
st.set_page_config(
    page_title="Log Cake Protocol",
    page_icon="🪵",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Mountains+of+Christmas:wght@700&family=Inter:wght@400;600;800&display=swap');
        
        /* ANIMATED SNOW */
        @keyframes snowfall {
            0% { transform: translateY(-10px) rotate(0deg); opacity: 1; }
            100% { transform: translateY(100vh) rotate(360deg); opacity: 0.3; }
        }
        
        .snowflake {
            position: fixed;
            top: -10px;
            color: white;
            font-size: 1.5rem;
            text-shadow: 0 0 5px #fff;
            animation: snowfall linear infinite;
            pointer-events: none;
            z-index: 1000;
        }
        
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            color: #f0f0f0;
        }
        
        /* Force dark Christmas background */
        .stApp {
            background: linear-gradient(180deg, #0f2027 0%, #1a472a 50%, #2c5364 100%) !important;
        }
        
        /* Dark theme for all containers */
        .stApp > header, .stApp section[data-testid="stSidebar"] {
            background-color: #0f2027 !important;
        }
        
        section[data-testid="stSidebar"] > div {
            background-color: #1a472a !important;
        }
        
        #MainMenu, footer, header { visibility: hidden; }
        .block-container {
            padding-top: 2rem !important;
            padding-bottom: 3rem !important;
            max-width: 700px;
        }
        
        .app-header {
            text-align: center;
            padding: 20px 0;
            margin-bottom: 10px;
        }
        .app-title {
            font-family: 'Mountains of Christmas', cursive;
            font-size: 3rem;
            font-weight: 700;
            background: linear-gradient(135deg, #c41e3a, #ff6b6b, #ffd93d);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            margin-bottom: 5px;
        }
        .app-subtitle {
            font-size: 1rem;
            color: #98d8aa;
            font-style: italic;
        }
        
        .result-card {
            background: linear-gradient(135deg, #1a472a 0%, #2d5a3d 100%);
            border-radius: 16px;
            padding: 20px;
            margin-top: 20px;
            border: 2px solid #c41e3a;
            box-shadow: 0 4px 20px rgba(196, 30, 58, 0.3);
        }
        
        .observation-box {
            background: linear-gradient(135deg, #8b0000, #c41e3a);
            border-left: 4px solid #ffd700;
            padding: 15px;
            border-radius: 8px;
            margin-top: 15px;
            font-style: italic;
            color: #fff;
        }
        
        /* SLIDER STYLING - Festive & Big */
        .stSlider > div > div > div > div {
            background-color: #2d5a3d !important;
            height: 10px !important;
        }
        .stSlider > div > div > div > div > div {
            background-color: #c41e3a !important;
        }
        .stSlider [data-baseweb="slider"] > div {
            background: linear-gradient(90deg, #1a472a, #2d5a3d) !important;
        }
        /* Slider thumb value - BIG & FUN */
        .stSlider [data-testid="stThumbValue"] {
            color: #ffd700 !important;
            font-weight: 800 !important;
            font-size: 2rem !important;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
        }
        /* Slider min/max values */
        .stSlider > div > div > div:first-child,
        .stSlider > div > div > div:last-child {
            color: #98d8aa !important;
            font-size: 1.5rem !important;
            font-weight: 700 !important;
        }
        /* Camera permission text - FORCE VISIBLE (Streamlit uses a white background here) */
        [data-testid="stCameraInput"] * {
            color: #000000 !important;
        }
        
        /* Camera widget inner container */
        [data-testid="stCameraInput"] > div {
            background-color: #222222 !important;
            padding: 20px !important;
            border-radius: 10px !important;
        }
        
        /* Camera link styling - override the wildcard above */
        [data-testid="stCameraInput"] a {
            color: #ff4444 !important;
            text-decoration: underline !important;
        }

        /* FIX JSON READABILITY using dark background */
        [data-testid="stJson"] {
            background-color: #222222 !important;
            color: #ffffff !important;
            border-radius: 8px;
            padding: 15px;
        }
        [data-testid="stJson"] span {
            /* Force syntax highlighting colors to be visible or white */
            color: #e0e0e0 !important;
        }

        /* FORCE CAMERA WRAPPER TEXT */
        .camera-wrapper {
            background-color: #222222;
            border-radius: 10px;
            padding: 10px;
        }
        .camera-wrapper p, .camera-wrapper div, .camera-wrapper span, .camera-wrapper label {
            color: #ffffff !important;
        }

        /* FILE UPLOADER TEXT FIX */
        [data-testid="stFileUploader"] div, [data-testid="stFileUploader"] span, [data-testid="stFileUploader"] small {
            color: #ffffff !important;
        }
        
        /* FORCE ALL TEXT TO BE READABLE */
        .stApp p, .stApp span, .stApp label {
            color: #ffffff !important;
        }
        
        /* Slider label */
        .stSlider label, .stSlider p {
            color: #ffffff !important;
        }
        
        /* TAB STYLING - Dark green background for readability */
        .stTabs [data-baseweb="tab-list"] {
            background-color: #1a472a !important;
            border-radius: 10px;
            padding: 5px;
            gap: 5px;
        }
        .stTabs [data-baseweb="tab"] {
            color: #ffffff !important;
            background-color: transparent !important;
            border-radius: 8px;
            padding: 10px 20px;
        }
        .stTabs [data-baseweb="tab"][aria-selected="true"] {
            background-color: #c41e3a !important;
            color: #ffffff !important;
        }
        .stTabs [data-baseweb="tab"]:hover {
            background-color: rgba(196, 30, 58, 0.5) !important;
        }
        
        /* Tab panel content area */
        .stTabs [data-baseweb="tab-panel"] {
            background-color: rgba(26, 71, 42, 0.3) !important;
            border-radius: 0 0 10px 10px;
            padding: 15px;
        }
        
        /* Caption text */
        .stCaption, small, .stApp small {
            color: #cccccc !important;
        }
        
        /* Markdown headers */
        .stApp h1, .stApp h2, .stApp h3 {
            color: #ffd700 !important;
        }
        
        /* Info/Warning boxes */
        .stAlert {
            background-color: rgba(26, 71, 42, 0.8) !important;
            color: #ffffff !important;
        }
        
        /* Festive button styling - NOT full width */
        .stButton {
            display: flex;
            justify-content: center;
        }
        .stButton > button {
            background: linear-gradient(135deg, #c41e3a, #8b0000) !important;
            color: white !important;
            border: none;
            border-radius: 25px;
            padding: 10px 30px !important;
            font-weight: 600;
            width: auto !important;
        }
        
        /* Camera/Upload widget - Dark background */
        [data-testid="stFileUploader"], [data-testid="stCameraInput"] {
            background-color: #1a472a !important;
            border-radius: 10px;
            padding: 15px;
        }
        
        /* Camera button */
        [data-testid="stCameraInput"] button {
            background-color: #c41e3a !important;
            color: white !important;
        }
        
        /* File uploader text */
        [data-testid="stFileUploader"] section {
            background-color: #2d5a3d !important;
            border: 2px dashed #98d8aa !important;
            border-radius: 10px;
        }
        
        /* Browse files button */
        [data-testid="stFileUploader"] button {
            background-color: #c41e3a !important;
            color: white !important;
            border: none !important;
        }
        
        /* File uploader small text */
        [data-testid="stFileUploader"] small {
            color: #98d8aa !important;
        }
    </style>
    
    <!-- Snowflakes -->
    <div class="snowflake" style="left: 10%; animation-duration: 10s;">❄</div>
    <div class="snowflake" style="left: 20%; animation-duration: 12s; animation-delay: 1s;">❅</div>
    <div class="snowflake" style="left: 30%; animation-duration: 8s; animation-delay: 2s;">❆</div>
    <div class="snowflake" style="left: 50%; animation-duration: 15s; animation-delay: 0.5s;">❄</div>
    <div class="snowflake" style="left: 70%; animation-duration: 9s; animation-delay: 3s;">❅</div>
    <div class="snowflake" style="left: 85%; animation-duration: 11s; animation-delay: 1.5s;">❆</div>
    <div class="snowflake" style="left: 95%; animation-duration: 14s; animation-delay: 2.5s;">❄</div>
""", unsafe_allow_html=True)


# ==========================================
# 2. PYDANTIC DATA STRUCTURE
# ==========================================
class LogAnalysis(BaseModel):
    log_found: bool = Field(..., description="Whether a log cake was detected in the image.")
    start_x_norm: float = Field(0.0, description="Normalized X coordinate (0.0-1.0) where the cake begins on the left.")
    end_x_norm: float = Field(1.0, description="Normalized X coordinate (0.0-1.0) where the cake ends on the right.")
    density_profile: List[float] = Field(
        [1.0, 1.0, 1.0, 1.0, 1.0],
        description="List of 5 numbers representing the visual relative thickness/mass at 0%, 25%, 50%, 75%, and 100% of the cake's length. 1.0 is baseline. A stump might be 1.5 or 1.8. A thin branch might be 0.7."
    )
    left_to_right_density_ratio: float = Field(1.0, description="Legacy field, keep for compatibility. Average of first 2 points / Average of last 2 points.")
    witty_observation: str = Field("", description="A tongue-in-cheek engineering observation about the cake's structural properties.")


# ==========================================
# 3. VISION FUNCTION (Gemini 3.0 Flash)
# ==========================================
def analyze_cake(api_key: str, image_bytes: bytes) -> Optional[LogAnalysis]:
    """Use Gemini 3.0 Flash Vision to analyze the log cake geometry."""
    import google.generativeai as genai
    
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-3-flash-preview')
    
    system_prompt = """You are an expert pastry geometrician AI. Your mission involves High-Precision Yule Log Analysis.

Analyze this image of a Yule Log cake. 

CRITICAL MISSION 1: FIND THE FULL EXTENT (FORCE BOUNDARIES)
The user is complaining that you are ignoring the "thin tail" of the log.
- The cake usually spans from ~10% to ~90% of the image width.
- If you think the cake ends at 50% or 60% (middle of image), YOU ARE LIKELY WRONG. Look further right.
- The "right end" is the absolute last pixel of chocolate texture, even if it's a thin branch.
- INCLUDE everything that is chocolate.

CRITICAL MISSION 2: DENSITY PROFILING (5-POINT ARRAY)
The user is complaining that "Slice 2 is denser than Slice 3". You must solve this by returning a granular density profile.
Estimate the vertical thickness/visual mass at 5 equidistant points along the cake (0%, 25%, 50%, 75%, 100%).
- 1.0 = Standard thickness
- 1.5 = Thick Stump (50% thicker than standard)
- 2.0 = Massive Stump (Double thickness)
- 0.8 = Thin Branch

Example for a "Hammer" cake (Huge Stum on Left, Thin on Right):
"density_profile": [1.8, 1.8, 0.8, 0.8, 0.8] 
(This tells the algorithm: "Left is huge, right is thin". The cuts on the left will be very close together to compensate.)

CRITICAL MISSION 3: WITTY ENGINEERING COMMENTARY
Make a brief, dry engineering observation about the cake's structural mass distribution.

Return ONLY valid JSON (no markdown):
{
  "log_found": true,
  "start_x_norm": 0.1,
  "end_x_norm": 0.9,
  "density_profile": [1.5, 1.2, 1.0, 0.9, 0.8],
  "left_to_right_density_ratio": 1.4,
  "witty_observation": "Mass concentration detected in the primary quadrant. Compensating slice width accordingly."
}

If no log cake is found, return log_found: false."""

    try:
        image_part = {'mime_type': 'image/jpeg', 'data': image_bytes}
        response = model.generate_content([system_prompt, image_part])
        raw_text = response.text
        
        # Clean up markdown if present
        if "```json" in raw_text:
            raw_text = raw_text.split("```json")[1].split("```")[0]
        elif "```" in raw_text:
            raw_text = raw_text.split("```")[1].split("```")[0]
        
        data = json.loads(raw_text)
        return LogAnalysis(**data)
        
    except Exception as e:
        st.error(f"Vision Analysis Error: {str(e)}")
        return None


# ==========================================
# 4. THE MATH LOGIC (Density-Adjusted Cuts)
# ==========================================
def calculate_cuts(analysis: LogAnalysis, num_guests: int, img_width: int) -> List[int]:
    """
    Calculate pixel x-coordinates for cut lines that result in equal-volume segments.
    
    The density ratio creates a linear taper across the cake.
    We integrate under this density curve to find equal-area segments.
    """
    if not analysis.log_found:
        return []
    
    # Convert normalized coordinates to pixels
    start_px = int(analysis.start_x_norm * img_width)
    end_px = int(analysis.end_x_norm * img_width)
    cake_length = end_px - start_px
    
    if cake_length <= 0 or num_guests < 2:
        return []
    
    # Number of cuts = guests - 1
    num_cuts = num_guests - 1
    
    # Create a density profile along the cake based on the 5 points
    # We'll use 1000 sample points for precision
    num_samples = 1000
    
    # 5 Control Points
    control_points_x = np.linspace(0, num_samples - 1, 5)
    control_points_y = np.array(analysis.density_profile)
    
    # Interpolate to create full curve (1000 points)
    sample_indices = np.arange(num_samples)
    density_curve = np.interp(sample_indices, control_points_x, control_points_y)
    
    # Normalize so total "mass" (integral) equals the cake length
    # This maintains the units as "pixels of length"
    total_mass = np.sum(density_curve)
    
    # Calculate cumulative sum (integral)
    cumulative_mass = np.cumsum(density_curve)
    
    # Find the cut points where cumulative mass = k * (total/num_guests)
    total_integrated_mass = cumulative_mass[-1]
    target_mass_per_segment = total_integrated_mass / num_guests
    
    cut_positions = []
    for k in range(1, num_cuts + 1):
        target = k * target_mass_per_segment
        # Find the index where cumulative mass first exceeds the target
        idx = np.searchsorted(cumulative_mass, target)
        # Convert index back to pixel position
        pixel_offset = int((idx / num_samples) * cake_length)
        cut_x = start_px + pixel_offset
        cut_positions.append(cut_x)
    
    return cut_positions


# ==========================================
# 5. DRAWING FUNCTION
# ==========================================
def draw_cuts(image: Image.Image, cut_positions: List[int], analysis: LogAnalysis) -> Image.Image:
    """Draw festive cut lines on the cake image."""
    img = image.copy()
    width, height = img.size  # Restore dimensions
    
    start_px = int(analysis.start_x_norm * width)
    end_px = int(analysis.end_x_norm * width)
    
    # --- 1. HOLOGRAPHIC DENSITY OVERLAY ---
    # Create a heatmap overlay
    overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    
    # Interpolate density for visualization
    # We map the 5 profile points to the pixel range start_px -> end_px
    visual_width = end_px - start_px
    if visual_width > 0:
        control_points_x = np.linspace(start_px, end_px, 5)
        control_points_y = np.array(analysis.density_profile)
        
        # Max density for normalization
        max_density = max(analysis.density_profile)
        min_density = min(analysis.density_profile)
        range_density = max_density - min_density if max_density > min_density else 1.0
        
        # Scan across the cake
        for x in range(start_px, end_px, 4):
            # Interpolate density at this X
            density = np.interp(x, control_points_x, control_points_y)
            
            # Normalize density for color (0.0 to 1.0)
            # Higher density = Red, Lower = Green
            intensity = (density - min_density) / range_density
            
            # Heatmap Gradient: Green (Low) -> Yellow -> Red (High)
            r = int(255 * intensity)
            g = int(255 * (1 - intensity))
            b = 0
            
            # Opacity also follows density slightly (more dense = more visible)
            alpha = int(30 + (50 * intensity))
            
            # Draw strip
            overlay_draw.line([(x, 0), (x, height)], fill=(r, g, b, alpha), width=4)

        
    # Composite overlay
    img = Image.alpha_composite(img.convert('RGBA'), overlay)
    draw = ImageDraw.Draw(img)
    
    # --- 2. BOUNDARY LINES (Tech Style) ---
    # Start Line (Cyan)
    draw.line([(start_px, 0), (start_px, height)], fill=(0, 255, 255, 128), width=3) 
    # End Line (Cyan)
    draw.line([(end_px, 0), (end_px, height)], fill=(0, 255, 255, 128), width=3) 
    
    # --- 3. CUT LINES (Laser Effect) ---
    for x in cut_positions:
        # Outer Glow (Wide, Low Opacity)
        draw.line([(x, 0), (x, height)], fill=(255, 0, 0, 60), width=12)
        # Inner Glow (Medium, Med Opacity)
        draw.line([(x, 0), (x, height)], fill=(255, 50, 50, 150), width=6)
        # Core (Thin, High Opacity, Solid Bright) 
        draw.line([(x, 0), (x, height)], fill=(255, 200, 200, 255), width=2)

    # --- 4. SEGMENT LABELS (Floating Badges) ---
    label_font = get_font(40) # Fallback variable name, actually used for loop logic? No, let's just use get_font inside.
    
    # Create badge points
    boundaries = [start_px] + cut_positions + [end_px]
    cake_width = end_px - start_px
    
    # Pre-load fonts
    font_badge_num = get_font(18)
    font_pct = get_font(50)
    font_label = get_font(14)
    
    for i in range(len(boundaries) - 1):
        mid_x = (boundaries[i] + boundaries[i+1]) // 2
        label = str(i + 1)
        
        # Calculate width percentage of this slice relative to total cake
        slice_width_px = boundaries[i+1] - boundaries[i]
        width_pct = (slice_width_px / cake_width) * 100
        
        # Draw a "tech" badge for the slice NUMBER (Small, Top)
        # Circle background
        y_pos_badge = 40
        r = 15
        left_up = (mid_x - r, y_pos_badge - r)
        right_down = (mid_x + r, y_pos_badge + r)
        
        draw.ellipse([left_up, right_down], fill=(255, 215, 0, 200), outline=(255, 255, 255), width=2)
        
        # Centered Number (Small)
        text_w = draw.textlength(label, font=font_badge_num)
        draw.text((mid_x - text_w/2, y_pos_badge - 10), label, fill="black", font=font_badge_num)
        
        # --- BIG WIDTH % (Centered in slice) ---
        pct_text = f"{int(width_pct)}%"
        pct_w = draw.textlength(pct_text, font=font_pct)
        
        # Draw text with heavy stroke for readability over cake
        draw.text((mid_x - pct_w/2, height/2 - 25), pct_text, fill="white", font=font_pct, stroke_width=4, stroke_fill="black")
        
        # "WIDTH" label below number
        draw.text((mid_x - 20, height/2 + 30), "WIDTH", fill="#ddd", font=font_label, stroke_width=2, stroke_fill="black")
    
    return img.convert("RGB")


# ==========================================
# 6. MAIN APP
# ==========================================
def main():
    # --- HEADER ---
    st.markdown("""
        <div class="app-header">
            <div style="font-size: 3rem;">🪵🎄🍰</div>
            <div class="app-title">The Log Cake Protocol</div>
            <div class="app-subtitle">Preventing family feuds over the chocolate stump using Computer Vision.</div>
        </div>
    """, unsafe_allow_html=True)
    
    # --- API KEY (Try secrets first, then sidebar) ---
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except:
        api_key = st.sidebar.text_input("Gemini API Key", type="password")
        if not api_key:
            st.info("👈 Please enter your Gemini API Key in the sidebar to enable the vision AI.")
    
    # --- GUEST SLIDER ---
    num_guests = st.slider(
        "🍽️ How many guests are fighting over this cake?",
        min_value=2,
        max_value=10,
        value=5,
        help="The algorithm will calculate equal-volume portions for this many people."
    )
    
    st.markdown("---")
    
    # --- Initialize session state ---
    if 'processed_image' not in st.session_state:
        st.session_state.processed_image = None
        st.session_state.analysis_result = None
    
    # --- CAMERA INPUT (only show if no image processed yet) ---
    if st.session_state.processed_image is None:
        st.markdown("### 📸 Photograph the Target")
        st.caption("Take a top-down photo of your Yule Log for optimal geometric analysis.")
        
        tab1, tab2 = st.tabs(["Camera", "Upload"])
        
        with tab1:
            st.markdown('<div class="camera-wrapper">', unsafe_allow_html=True)
            captured = st.camera_input("Capture the log cake", label_visibility="collapsed")
            st.markdown('</div>', unsafe_allow_html=True)
        with tab2:
            uploaded = st.file_uploader("Upload image", type=["jpg", "jpeg", "png"], label_visibility="collapsed")
        
        active_image = uploaded if uploaded else captured
        
        # --- PROCESSING ---
        if active_image and api_key:
            with st.spinner("🔬 Analyzing cake geometry and density distribution..."):
                image_bytes = active_image.getvalue()
                image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
                
                analysis = analyze_cake(api_key, image_bytes)
                
                if analysis and analysis.log_found:
                    st.session_state.processed_image = image
                    st.session_state.analysis_result = analysis
                    st.rerun()
                elif analysis and not analysis.log_found:
                    st.warning("🤔 No log cake detected. Is this a fruitcake? We don't handle those.")
    
    # --- SHOW RESULTS (if image was processed) ---
    if st.session_state.processed_image is not None and st.session_state.analysis_result is not None:
        image = st.session_state.processed_image
        analysis = st.session_state.analysis_result
        
        # Button to retake
        if st.button("📷 Analyze a Different Cake"):
            st.session_state.processed_image = None
            st.session_state.analysis_result = None
            st.rerun()
        
        # Calculate the cut positions
        cut_positions = calculate_cuts(analysis, num_guests, image.width)
        
        # Draw the cuts
        result_image = draw_cuts(image, cut_positions, analysis)
        
        # Display result (no wrapper div - it doesn't work in Streamlit)
        st.image(result_image, use_container_width=True)
        
        # Stats in Pill Boxes
        density_desc = "Balanced" if 0.95 <= analysis.left_to_right_density_ratio <= 1.05 else (
            "Left-Heavy" if analysis.left_to_right_density_ratio > 1.05 else "Right-Heavy"
        )
        
        st.markdown(f"""
            <div style="display: flex; justify-content: center; gap: 15px; margin: 20px 0; flex-wrap: wrap;">
                <div style="background: linear-gradient(135deg, #c41e3a, #8b0000); padding: 15px 25px; border-radius: 50px; text-align: center; min-width: 100px;">
                    <div style="font-size: 0.8rem; color: #ffcccc; text-transform: uppercase; letter-spacing: 1px;">Guests</div>
                    <div style="font-size: 1.8rem; font-weight: 800; color: white;">{num_guests}</div>
                </div>
                <div style="background: linear-gradient(135deg, #1a472a, #2d5a3d); padding: 15px 25px; border-radius: 50px; text-align: center; min-width: 100px;">
                    <div style="font-size: 0.8rem; color: #98d8aa; text-transform: uppercase; letter-spacing: 1px;">Cuts</div>
                    <div style="font-size: 1.8rem; font-weight: 800; color: white;">{len(cut_positions)}</div>
                </div>
                <div style="background: linear-gradient(135deg, #b8860b, #daa520); padding: 15px 25px; border-radius: 50px; text-align: center; min-width: 100px;">
                    <div style="font-size: 0.8rem; color: #fff8dc; text-transform: uppercase; letter-spacing: 1px;">Profile</div>
                    <div style="font-size: 1.2rem; font-weight: 800; color: white;">{density_desc}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        # Witty observation
        if analysis.witty_observation:
            st.markdown(f"""
                <div class="observation-box">
                    🧪 <strong>Engineering Assessment:</strong><br>
                    {analysis.witty_observation}
                </div>
            """, unsafe_allow_html=True)
        
        # Technical details (expandable)
        with st.expander("📐 Technical Readout"):
            st.json({
                "cake_start_x": f"{analysis.start_x_norm:.2%}",
                "cake_end_x": f"{analysis.end_x_norm:.2%}",
                "density_ratio": f"{analysis.left_to_right_density_ratio:.2f}",
                "cut_pixel_positions": cut_positions,
                "math_logic_check": {
                    "density_start": f"{analysis.left_to_right_density_ratio:.2f}",
                    "density_end": "1.00",
                    "explanation": "If density_start > 1.0 (Left Heavy), the cumulative mass grows faster at the start, so cuts should be shifted Left (making Slice 1 narrower). If Slice 1 is wide, it means the input ratio was < 1.0 or the start/end detection is wrong."
                }
            })
    
    # --- FOOTER ---
    st.markdown("---")
    st.caption("Built with ❤️ and unnecessary engineering rigor. MIT License.")


if __name__ == "__main__":
    main()

