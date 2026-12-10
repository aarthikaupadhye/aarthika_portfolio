
# ✨ Living ASCII Portrait

An interactive, animated ASCII portrait built using HTML, CSS, and JavaScript. It transforms a portrait into a living digital artwork using ASCII characters, cinematic animations, and interactive visual effects.

This project brings a static portrait to life with flowing hair, animated eyes, cursor interactions, and a cinematic zoom effect.

## 🌌 Features

- **ASCII Portrait Rendering** – Converts a portrait into an interactive ASCII character composition.
- **Cinematic Reveal** – Characters gradually appear to reveal the complete portrait.
- **Smooth Face Zoom** – A cinematic camera movement brings the face into focus.
- **Animated Hair** – Flowing hair strands create a subtle sense of movement.
- **Eye Animation** – Animated eyes follow the cursor and blink every two seconds after the portrait forms.
- **Mouse Interaction** – A gentle localized hover ripple moves hair and clothing slightly; facial movement is tightly limited and eyes stay anchored while tracking the pointer.
- **Breathing Effect** – Subtle motion gives the portrait a living appearance.
- **Glow and Shimmer** – Reduced silver bloom and a restrained luminance palette retain clear eye and facial detail.
- **Synchronized Portfolio Caption** – The name, subtitle, and navigation move together with the cinematic camera and align beside the face on desktop; narrow screens keep the caption above the portrait.
- **Responsive Design** – Canvas adjusts to different screen sizes.

- **Portfolio Achievements** – Dedicated karate, NSS and youth representation sections, with responsive cards and navigation.

## 🛠️ Tech Stack

- HTML5
- CSS3
- JavaScript
- HTML Canvas API
- Python (optional, for generating ASCII portrait data)
- Pillow and NumPy (Python dependencies for portrait generation)

## 📁 Project Structure

```text
Living-ASCII-Portrait/
│
├── index.html
├── styles.css
├── portrait-data.js
├── wallpaper.js
├── assets/portrait.jpg
├── tools/build_portrait_data.py
└── README.md
```

### File Description

| File | Description |
|---|---|
| `index.html` | Main HTML structure and canvas element |
| `styles.css` | Full-screen layout and styling |
| `portrait-data.js` | Generated ASCII portrait data |
| `wallpaper.js` | Animation engine, rendering, and interactions |
| `assets/portrait.jpg` | Source photo the ASCII portrait is built from |
| `tools/build_portrait_data.py` | Python script for generating portrait data |

## 🚀 Getting Started

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
```

### 2. Open the Project

- Open Visual Studio Code.
- Select **File → Open Folder**.
- Choose the downloaded project folder.

### 3. Install Live Server

If you haven't already:

- Open the Extensions section in VS Code.
- Search for **Live Server**.
- Install the extension.

### 4. Run the Project

- Open `index.html`.
- Right-click inside the editor.
- Select **Open with Live Server**.

Your project will automatically open in your default browser.

That's it! Your Living ASCII Portrait is ready to run. ✨

## ⚙️ Regenerating the ASCII Portrait (Optional)

The project includes a Python script that generates the portrait data used by the JavaScript animation.

If you want to generate new portrait data, install the required dependencies:

```bash
python3 -m pip install Pillow numpy
```

Paths are relative to the project, so no editing is needed. Then run:

```bash
python3 tools/build_portrait_data.py
```

If you swap in a different photo, re-trace the hair/face/eye/hand shapes (`SILHOUETTE`, `FACE_POLY`, `EYE_L`, `EYE_R`, ...) at the top of the script in that photo's pixel coordinates. `tools/preview/mask_preview.png` shows the regions to check them.

This generates the updated `portrait-data.js` file.

**Note:** Python is only required for regenerating portrait data. You don't need it to run the existing project through Live Server.

## 🎨 How It Works

1. A portrait is processed into a grid of ASCII characters.
2. The generated data stores character positions, brightness, and portrait-region information.
3. JavaScript renders the characters on an HTML Canvas.
4. Animation effects control the portrait reveal, camera movement, hair motion, and eye interactions.
5. Mouse movement controls the eyes without displacing the portrait.

## 💡 Highlights

This project explores how code can transform a static image into an interactive digital experience.

Instead of simply displaying an image, it uses ASCII characters, animation, and real-time interactions to create something that feels alive.

**Built with code, creativity, and a little bit of imagination.**

## 📜 License

No license has been specified for this project yet.


## Featured project: Kala Setu 2047

The portfolio includes a Kala Setu project card and linked case study covering Srujan, Setu Bazaar, Anubhav, Aarogya Setu, Setu Capital and the Impact Dashboard. This is a description of the team prototype, not a bundled or deployed Kala Setu application. Existing portrait animation, achievements and social links are unchanged.

## Dedicated project case studies

All three project cards on the homepage are clickable, opening standalone responsive pages in the same tab:
- `projects/riverpulse.html`
- `projects/weathergpt.html`
- `projects/kala-setu.html`

Each page includes an overview, workflow, technologies and related projects, with a back link to its homepage card. Case-study styles are in `projects/project-pages.css`. No additional dependencies or JavaScript are required for navigation. The full Kala Setu case study has been moved off the homepage. No live demo links or numerical results have been invented.

## Dedicated achievement pages

The Karate panel beside the Data Science projects contains three fully clickable achievement cards. Each opens a dedicated responsive page:
- `achievements/karate.html`
- `achievements/nss.html`
- `achievements/youth-representation.html`

All ten original milestones are preserved on the dedicated pages. The separate homepage Achievements section and navigation item have been removed; the Karate navigation link leads to the panel containing the three cards. Each detail page shares the existing project-page stylesheet and includes return links to its card and links to the other achievement pages. No new dependencies, certificates, photos or unprovided dates are added.
