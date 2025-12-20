# 🪵 The Log Cake Protocol 🍰
**Advanced Yule Log Geometry & Fairness Engine**

> *"Preventing family feuds over the chocolate stump using Computer Vision and unnecessary engineering rigor."*

![Demo](https://img.shields.io/badge/Status-Operational-brightgreen) ![Tech](https://img.shields.io/badge/Tech-Streamlit%20%7C%20Gemini%20Flash%20%7C%20Python-blue)

**The Log Cake Protocol** is a high-precision slicing tool designed for the holiday season. It uses **Google Gemini 3.0 Flash Preview** to analyze the visual density of a Yule Log cake (detecting thick stumps vs. thin branches) and calculates mathematically perfect cut lines to ensure every guest gets an equal *volume* of cake, regardless of shape.

---

## 🏗️ System Architecture

```mermaid
graph TD
    User([🎅 User]) -->|Uploads/Snaps Photo| Front[Streamlit Frontend]
    User -->|Sets Guest Count| Front
    
    subgraph "The Protocol (Backend)"
        Front -->|Raw Image| Preproc["Image Preprocessing (PIL)"]
        Preproc -->|Optimized Bytes| AI["Gemini 3.0 Flash Preview"]
        
        AI -->|Analysis Request| Brain[Gemini Cloud]
        Brain -->|JSON Payload| AI
        
        subgraph "Math & Physic Engine"
            AI -- "Density Profile (5-Point Array)" --> Math[Volume Integrator]
            Math -->|Interpolation| Curve[Continuous Density Curve]
            Curve -->|Integration| Cuts[Calculate Cut Coordinates]
        end
        
        Cuts -->|Cut Positions| Render[Holographic Rendering Engine]
        AI -- "Density Data" --> Render
        
        Render -->|Laser Lines & Heatmap| FinalImg[Augmented Reality Overlay]
    end
    
    FinalImg -->|Display Result| Front
    Brain -- "Witty Engineering Comment" --> Front
```

---

## 🚀 Key Features

### 1. Five-Point Density Profiling
Unlike standard "equal width" slicers, the Protocol analyzes the cake's thickness at 5 control points.
- **The Stump Problem:** A thick "stump" on the left is detected (Density > 1.0).
- **The Branch Problem:** A thin tail on the right is detected (Density < 0.8).
- **The Solution:** Slices on the left are narrower; slices on the right are wider. Volume remains constant.

### 2. Holographic Thermal Overlay
The app projects a semi-transparent **Density Heatmap** onto the cake:
- 🔴 **Red Zones**: High-density chocolate concentration (Thick cuts disallowed).
- 🟢 **Green Zones**: Low-density areas (Generous width allowance).

### 3. Sci-Fi UI Overlay
- **Laser-Guided Cut Lines**: Glowing red/white indicators for precision knife work.
- **Tech Badges**: Floating HUD elements displaying the exact width-percentage of each slice.
- **Snowfall Particles**: Because it's Christmas.

---

## 🛠️ Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/wongqihan/logcakeprotocol.git
   cd logcakeprotocol
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up API Key:**
   - Get a key from [Google AI Studio](https://aistudio.google.com/).
   - Create a `.streamlit/secrets.toml` file:
     ```toml
     GEMINI_API_KEY = "your_key_here"
     ```

4. **Initiate Protocol:**
   ```bash
   streamlit run app.py
   ```

---

## 🧑‍💻 Technical Stack
- **Frontend/App:** Streamlit
- **AI Vision:** Google Gemini 2.0 Flash (Experimental)
- **Math/Logic:** NumPy (Trapezoidal Integration)
- **Image Processing:** Python Pillow (PIL)

---

*Built with ❤️ and excessive engineering by **Antigravity**.*
