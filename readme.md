# 🌋 Global Volcanoes: Animated Data Visualization

> This project visualizes global volcano data with an artistic animated map using Python and matplotlib. Each volcano is represented by a rounded triangle "flame" and surrounding particles, with interactive tooltips showing volcano information on hover.

---

## ✨ Features

- **Animated Visualization:** Volcano "flames" and particles gently move to simulate dynamic fire.
- **Gradient Colors:** Each volcano has a unique color gradient for both the flame and its particles.
- **Rounded Triangle Flames:** Volcanoes are shown as rounded triangles with customizable size and position.
- **Interactive Tooltips:** Hovering over particles displays volcano name, country, and elevation in a styled tooltip.
- **Responsive Animation:** Animation remains smooth even when interacting with the plot.
- **Customizable Appearance:** Easily adjust flame size, color, and animation parameters.

---

## ⚙️ Requirements

- Python 3.7+
- pandas
- numpy
- matplotlib
- mplcursors
- pillow *(for GIF export)*

Install dependencies:
```bash
pip install pandas numpy matplotlib mplcursors pillow
```

---

## 📊 Data Format

Place your volcano data CSV at `data/volcano_data.csv` with at least the following columns:

| name | country | latitude | longitude | elevation |
|------|---------|----------|-----------|-----------|

Example:
```csv
name,country,latitude,longitude,elevation
Mount Fuji,Japan,35.3606,138.7274,3776
Etna,Italy,37.7510,14.9934,3329
```

---

## 🚀 Usage

Run the script from the `src` directory:
```bash
python animation.py
```
An animated window will appear. Hover over the glowing particles to see volcano information.

If you have enabled GIF/PNG export, check the `data/` folder for:
- `volcano_animation.gif` (animated demo)
- `volcano_snapshot.png` (static snapshot)

---

## 🎨 Customization

- **Flame Size & Position:** Adjust `size = elev[i] / 180` and `offset_val` in the code.
- **Colors:** The `random_gradient_colors` function controls the color schemes.
- **Title:** Change the `plt.title(...)` line for a custom title.

---

## 📝 Notes

- The font "American Typewriter" is used for the title and tooltips. If your system does not have this font, matplotlib will fall back to the default.
- The animation is optimized for desktop environments. For best results, use a Python script runner (not Jupyter inline).

---

## 📄 License

MIT License