"""
Shared 3D & Glassmorphic UI theme, sidebar branding, and layout helpers for
Campus Clubs – College Club Management System.
"""

import html
import json
import streamlit as st
import streamlit.components.v1 as components

NAVY_BG = "#070D1A"
CYAN_ACCENT = "#06B6D4"
CYAN_LIGHT = "#38BDF8"


def apply_theme() -> None:
    """Apply dark navy & cyan glassmorphic 3D styling across all pages."""
    st.markdown(
        """
        <style>
        /* Layered ambient 3D background */
        .stApp {
            background:
                radial-gradient(circle at 12% 15%, rgba(6, 182, 212, 0.12) 0%, transparent 38%),
                radial-gradient(circle at 88% 22%, rgba(30, 64, 175, 0.22) 0%, transparent 42%),
                radial-gradient(circle at 50% 90%, rgba(14, 116, 144, 0.10) 0%, transparent 45%),
                linear-gradient(160deg, #060B16 0%, #0A1428 55%, #070E1C 100%);
        }

        /* Subtle geometric background shapes (non-interactive, low-cost) */
        .geo-bg {
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: 0;
            overflow: hidden;
        }
        .geo-ring-1 {
            position: absolute;
            top: -90px;
            right: -90px;
            width: 340px;
            height: 340px;
            border-radius: 50%;
            border: 1px solid rgba(6, 182, 212, 0.14);
            box-shadow: 0 0 60px rgba(6, 182, 212, 0.06);
        }
        .geo-ring-2 {
            position: absolute;
            bottom: -110px;
            left: 14%;
            width: 260px;
            height: 260px;
            border-radius: 28px;
            border: 1px solid rgba(56, 189, 248, 0.10);
            transform: rotate(24deg);
        }

        .block-container {
            position: relative;
            z-index: 1;
            padding-top: 1.6rem;
            padding-bottom: 2.5rem;
            max-width: 1220px;
        }

        /* Glassmorphic Sidebar */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(11, 21, 40, 0.96) 0%, rgba(7, 13, 26, 0.98) 100%);
            border-right: 1px solid rgba(56, 189, 248, 0.14);
            backdrop-filter: blur(12px);
        }

        .sidebar-brand {
            background: linear-gradient(135deg, rgba(6, 182, 212, 0.18) 0%, rgba(30, 58, 138, 0.35) 100%);
            border: 1px solid rgba(6, 182, 212, 0.35);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.08);
            color: #F8FAFC;
            padding: 1rem 1.1rem;
            border-radius: 12px;
            margin-bottom: 1rem;
        }
        .sidebar-brand-title {
            font-size: 1.08rem;
            font-weight: 700;
            margin: 0;
            letter-spacing: 0.01em;
            color: #F8FAFC;
        }
        .sidebar-brand-sub {
            font-size: 0.78rem;
            color: #94A3B8;
            margin: 0.25rem 0 0 0;
        }

        /* Glassmorphic 3D Page Header */
        .page-header {
            background: linear-gradient(135deg, rgba(15, 26, 46, 0.84) 0%, rgba(11, 20, 38, 0.72) 100%);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(56, 189, 248, 0.18);
            border-left: 4px solid #06B6D4;
            border-radius: 14px;
            padding: 1.15rem 1.4rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.36), inset 0 1px 0 rgba(255, 255, 255, 0.06);
        }
        .page-header h1 {
            color: #F8FAFC;
            font-size: 1.65rem;
            font-weight: 700;
            margin: 0;
            line-height: 1.25;
        }
        .page-header p {
            color: #94A3B8;
            font-size: 0.94rem;
            margin: 0.35rem 0 0 0;
        }

        /* 3D Floating Info Cards (Clubs & Events) */
        .info-card {
            background: linear-gradient(145deg, rgba(17, 30, 54, 0.82) 0%, rgba(11, 20, 38, 0.76) 100%);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(56, 189, 248, 0.16);
            border-radius: 14px;
            padding: 1.05rem 1.2rem;
            margin-bottom: 0.85rem;
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.05);
            transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
        }
        .info-card:hover {
            transform: translateY(-4px);
            border-color: rgba(6, 182, 212, 0.50);
            box-shadow: 0 16px 34px rgba(6, 182, 212, 0.14), 0 8px 20px rgba(0, 0, 0, 0.40);
        }
        .info-card-title {
            color: #F8FAFC;
            font-size: 1.04rem;
            font-weight: 700;
            margin: 0 0 0.38rem 0;
        }
        .info-card-meta {
            color: #CBD5E1;
            font-size: 0.86rem;
            margin: 0 0 0.45rem 0;
        }
        .badge-navy {
            display: inline-block;
            background: rgba(6, 182, 212, 0.14);
            color: #38BDF8;
            border: 1px solid rgba(6, 182, 212, 0.32);
            border-radius: 999px;
            padding: 0.15rem 0.65rem;
            font-size: 0.78rem;
            font-weight: 600;
        }

        /* Section Headings */
        .section-title {
            color: #E2E8F0;
            font-size: 1.08rem;
            font-weight: 700;
            margin-bottom: 0.6rem;
            letter-spacing: 0.01em;
        }

        /* Elevated Primary Buttons */
        button[kind="primary"] {
            background: linear-gradient(135deg, #06B6D4 0%, #0284C7 100%) !important;
            color: #04121E !important;
            font-weight: 700 !important;
            border: none !important;
            box-shadow: 0 6px 18px rgba(6, 182, 212, 0.28) !important;
            transition: transform 0.18s ease, box-shadow 0.18s ease !important;
        }
        button[kind="primary"]:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 10px 24px rgba(6, 182, 212, 0.40) !important;
        }

        /* Tabs & Form Polish */
        button[data-baseweb="tab"] {
            font-weight: 600;
            color: #94A3B8;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #38BDF8 !important;
        }
        div[data-testid="stForm"] {
            background: rgba(15, 26, 46, 0.55);
            border: 1px solid rgba(56, 189, 248, 0.14);
            border-radius: 14px;
            padding: 1.15rem;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.24);
        }

        /* Respect reduced motion preferences */
        @media (prefers-reduced-motion: reduce) {
            .info-card, button[kind="primary"] {
                transition: none !important;
                transform: none !important;
            }
        }
        </style>
        <div class="geo-bg" aria-hidden="true">
            <div class="geo-ring-1"></div>
            <div class="geo-ring-2"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> None:
    """Render consistent glassmorphic branding in the sidebar."""
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <p class="sidebar-brand-title">🎓 Campus Clubs</p>
                <p class="sidebar-brand-sub">College Club &amp; Membership Portal</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption(
            "Navigate between Dashboard, Students, Clubs, Memberships, Events, and Event Registrations above."
        )


def render_page_header(title: str, subtitle: str) -> None:
    """Render a consistent glassmorphic 3D page header."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    st.markdown(
        f"""
        <div class="page-header">
            <h1>{safe_title}</h1>
            <p>{safe_sub}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_3d_kpi_row(cards: list[dict]) -> None:
    """
    Render 4 floating 3D-perspective KPI cards with smooth count-up animation
    using live MySQL values inside an isolated lightweight HTML component.
    """
    cards_json = json.dumps(cards)
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
      body {{ background: transparent; padding: 6px 2px 14px 2px; }}
      .grid {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 16px;
        perspective: 1000px;
      }}
      @media (max-width: 768px) {{
        .grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      }}
      .card {{
        background: linear-gradient(145deg, rgba(17, 30, 54, 0.90) 0%, rgba(10, 19, 36, 0.85) 100%);
        border: 1px solid rgba(56, 189, 248, 0.20);
        border-top: 3px solid #06B6D4;
        border-radius: 14px;
        padding: 16px 18px;
        box-shadow: 0 12px 26px rgba(0, 0, 0, 0.36), inset 0 1px 0 rgba(255, 255, 255, 0.06);
        transform-style: preserve-3d;
        transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
        cursor: default;
      }}
      .card:hover {{
        border-color: rgba(6, 182, 212, 0.60);
        box-shadow: 0 18px 36px rgba(6, 182, 212, 0.20), 0 10px 22px rgba(0, 0, 0, 0.45);
      }}
      .top {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
      }}
      .label {{
        font-size: 12px;
        font-weight: 600;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
      }}
      .icon {{
        font-size: 18px;
        background: rgba(6, 182, 212, 0.14);
        border: 1px solid rgba(6, 182, 212, 0.28);
        border-radius: 9px;
        padding: 4px 8px;
      }}
      .val {{
        font-size: 32px;
        font-weight: 700;
        color: #F8FAFC;
        text-shadow: 0 0 18px rgba(6, 182, 212, 0.25);
        line-height: 1.1;
      }}
      @media (prefers-reduced-motion: reduce) {{
        .card {{ transition: none; transform: none !important; }}
      }}
    </style>
    </head>
    <body>
      <div class="grid" id="kpi-grid"></div>
      <script>
        const cards = {cards_json};
        const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        const grid = document.getElementById('kpi-grid');

        cards.forEach((c) => {{
          const el = document.createElement('div');
          el.className = 'card';
          el.innerHTML = `
            <div class="top">
              <span class="label">${{c.label}}</span>
              <span class="icon">${{c.icon}}</span>
            </div>
            <div class="val" data-target="${{c.value}}">${{reduced ? c.value : 0}}</div>
          `;

          if (!reduced) {{
            el.addEventListener('mousemove', (e) => {{
              const r = el.getBoundingClientRect();
              const x = (e.clientX - r.left) / r.width - 0.5;
              const y = (e.clientY - r.top) / r.height - 0.5;
              el.style.transform = `translateY(-4px) rotateX(${{-y * 8}}deg) rotateY(${{x * 8}}deg)`;
            }});
            el.addEventListener('mouseleave', () => {{
              el.style.transform = 'translateY(0px) rotateX(0deg) rotateY(0deg)';
            }});
          }}
          grid.appendChild(el);
        }});

        if (!reduced) {{
          document.querySelectorAll('.val').forEach((el) => {{
            const target = parseInt(el.dataset.target, 10) || 0;
            const duration = 550;
            const start = performance.now();
            function tick(now) {{
              const p = Math.min((now - start) / duration, 1);
              el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
              if (p < 1) requestAnimationFrame(tick);
            }}
            requestAnimationFrame(tick);
          }});
        }}
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=136)
