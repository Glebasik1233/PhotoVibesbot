# 📸 PhotoVibes Bot (RetroVibe AI)

![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![aiogram](https://img.shields.io/badge/aiogram-3.x-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

**PhotoVibes Bot** (also known as RetroVibe AI) is an asynchronous Telegram Bot that transforms your photos into stunning retro-style artworks using Artificial Intelligence. With the power of Stable Diffusion models running through the community-driven AI Horde cluster, you can turn any picture into a nostalgic masterpiece.

---

## 🌟 Features

- **90s Yearbook:** Transforms your photo into a professional 1990s American high school yearbook portrait (pastel backdrops, vintage film grain).
- **PS1 Game:** Turns you into a 32-bit low-poly retro video game character from the PlayStation 1 era.
- **Retro Anime:** Gives your picture a 1990s anime cel-shaded look, complete with vaporwave colors and vintage OVA aesthetics.
- **Asynchronous Architecture:** Built using `aiogram 3.x` to handle multiple requests concurrently.
- **Queue Status Polling:** Keeps users informed about their image generation queue status in real-time.

## 🛠️ Technology Stack

This project was built using modern Python frameworks and community APIs:

- **Language:** Python 3.9+
- **Bot Framework:** [aiogram 3.x](https://docs.aiogram.dev/) for asynchronous Telegram bot interactions.
- **Database:** `aiosqlite` for lightweight, asynchronous database management.
- **Environment Management:** `python-dotenv` for securely managing API tokens.
- **AI Image Generation:** [AI Horde API](https://aihorde.net/) (Crowdsourced GPU Cluster) utilizing **Stable Diffusion** (img2img pipelines).
- **Network Requests:** `aiohttp` for non-blocking HTTP requests.

## 🤖 Development & AI Assistance

**Author & Lead Developer:** [Gleb / Glebasik1233]

The core architectural design, state management, database integration, and feature implementation of this project were independently developed by me. 

During the development process, modern Large Language Models, specifically **Gemini 3.1 Pro**, were utilized as advanced coding assistants. The AI was used to help brainstorm ideas, refine certain code structures, and assist with documentation. However, the overarching vision, primary coding, debugging, and final assembly of the bot were entirely my own work.

## 🚀 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/PhotoVibesBot.git
   cd PhotoVibesBot
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows use `.venv\Scripts\activate`
   ```

3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables:**
   Rename `.env.example` to `.env` and configure your Telegram Bot Token:
   ```env
   BOT_TOKEN=your_telegram_bot_token_here
   ```

5. **Run the bot:**
   ```bash
   python -m app.main
   ```

## 📝 License

This project is open-source and available under the [MIT License](LICENSE).
