#!/usr/bin/env python3
"""Render UPAW's maintainable launch graphics and silent 15-second overview.

Requires Pillow and FFmpeg for this optional design task. Neither is a UPAW
runtime dependency. Run from any working directory with:

    python site/promo/render_assets.py
"""
from __future__ import annotations

import math
import os
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps, PngImagePlugin


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "site" / "assets"
SOURCE_ART = ASSETS / "upaw-workflow-art.png"
LIGHT_LOGO = ROOT / "plugin-assets" / "upaw-logo.png"
DARK_LOGO = ROOT / "plugin-assets" / "upaw-logo-dark.png"

VIDEO_WIDTH = 1280
VIDEO_HEIGHT = 720
VIDEO_FPS = 30
VIDEO_SECONDS = 15
INDIGO = "#5147E8"
INDIGO_DARK = "#161A38"
TEAL = "#00A98D"
CYAN = "#28C9E8"
INK = "#161A31"
MUTED = "#5E6884"
PAPER = "#F5F7FC"
WHITE = "#F8FAFF"
WINDOWS_FONTS = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
FONT_REGULAR_CANDIDATES = (
    WINDOWS_FONTS / "segoeui.ttf",
    Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
)
FONT_BOLD_CANDIDATES = (
    WINDOWS_FONTS / "segoeuib.ttf",
    Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
)
FONT_CJK_CANDIDATES = (
    WINDOWS_FONTS / "msjh.ttc",
    Path("/System/Library/Fonts/PingFang.ttc"),
    Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
    Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
    Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"),
)
FONT_CJK_BOLD_CANDIDATES = (
    WINDOWS_FONTS / "msjhbd.ttc",
    Path("/System/Library/Fonts/PingFang.ttc"),
    Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"),
    Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc"),
)


def font(size: int, *, bold: bool = False, cjk: bool = False) -> ImageFont.FreeTypeFont:
    candidates = ((FONT_CJK_BOLD_CANDIDATES + FONT_CJK_CANDIDATES)
                  if cjk and bold else
                  FONT_CJK_CANDIDATES if cjk else
                  FONT_BOLD_CANDIDATES + FONT_REGULAR_CANDIDATES if bold else
                  FONT_REGULAR_CANDIDATES + FONT_BOLD_CANDIDATES)
    for path in candidates:
        if path.is_file():
            return ImageFont.truetype(str(path), size=size)
    if cjk:
        raise SystemExit("A CJK font is required for the Traditional Chinese assets; install Noto Sans CJK, PingFang, or Microsoft JhengHei.")
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, face: ImageFont.FreeTypeFont,
              width: int) -> list[str]:
    if " " not in text:
        rows: list[str] = []
        row = ""
        for char in text:
            if row and draw.textbbox((0, 0), row + char, font=face)[2] > width:
                rows.append(row)
                row = char
            else:
                row += char
        if row:
            rows.append(row)
        return rows

    rows = []
    row = ""
    for word in text.split():
        candidate = f"{row} {word}".strip()
        if row and draw.textbbox((0, 0), candidate, font=face)[2] > width:
            rows.append(row)
            row = word
        else:
            row = candidate
    if row:
        rows.append(row)
    return rows


def draw_wrapped(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str,
                 face: ImageFont.FreeTypeFont, width: int, fill: str,
                 *, align: str = "left", spacing: int = 5) -> int:
    rows = wrap_text(draw, text, face, width)
    draw.multiline_text(xy, "\n".join(rows), font=face, fill=fill,
                        spacing=spacing, align=align)
    return len(rows)


def save_png(image: Image.Image, path: Path, *, title: str, description: str) -> None:
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("Title", title)
    metadata.add_text("Description", description)
    metadata.add_text("Source", "UPAW maintainer artwork; see docs/PROMOTION_KIT.md")
    image.save(path, format="PNG", optimize=True, compress_level=9, pnginfo=metadata)


def draw_workflow_diagram(*, traditional_chinese: bool) -> Image.Image:
    width, height = 1280, 640
    cjk = traditional_chinese
    canvas = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(canvas)

    # Subtle field marks orient the eye without turning the diagram into a dashboard.
    for x in range(40, width, 40):
        draw.line((x, 0, x, height), fill="#EEF1F8", width=1)
    for y in range(40, height, 40):
        draw.line((0, y, width, y), fill="#EEF1F8", width=1)

    if cjk:
        eyebrow = "UPAW  /  工作流程"
        title = "從目標走到可驗證的下一步"
        subtitle = "簡單任務維持直接；依風險與不確定性增加所需結構。"
        steps = [
            ("01 / ORIENT", "確認成果", "界定目標、限制，以及已知資訊"),
            ("02 / ADAPT", "調整投入", "依風險、範圍與不確定性選擇強度"),
            ("03 / ACT", "依授權行動", "工具與權限由宿主平台提供"),
            ("04 / VERIFY", "檢查結果", "用證據說明實際影響與限制"),
            ("05 / CONTINUE", "安全延續", "停止、交接，或恢復工作"),
        ]
        boundary_label = "宿主保有控制權"
        boundary_copy = "模型、工具、身分、權限與隔離由宿主決定；UPAW 提供流程指引與選用的本機 Runtime。"
        boundary_note = "Checkpoint 是工作紀錄，不是權限或沙箱。"
    else:
        eyebrow = "UPAW  /  THE WORKFLOW"
        title = "A clear path from intent to evidence."
        subtitle = "Simple work stays direct. Risk and uncertainty call for more structure."
        steps = [
            ("01 / ORIENT", "Define the outcome", "Name the goal, constraints, and what is known."),
            ("02 / ADAPT", "Match the effort", "Scale planning to risk, scope, and uncertainty."),
            ("03 / ACT", "Stay within authority", "The host provides tools and permissions."),
            ("04 / VERIFY", "Check the result", "Use evidence; report effects and limits."),
            ("05 / CONTINUE", "Leave a next step", "Stop cleanly, hand off, or resume."),
        ]
        boundary_label = "HOST AUTHORITY"
        boundary_copy = "The host controls models, tools, identity, permissions, and isolation. UPAW guides the workflow and optional local utilities."
        boundary_note = "A checkpoint is a record, not permission or a sandbox."

    draw.rounded_rectangle((48, 34, 76, 62), radius=9, fill=TEAL)
    draw.text((94, 34), eyebrow, font=font(16, bold=True, cjk=cjk), fill=INDIGO)
    draw.text((48, 84), title, font=font(37 if not cjk else 35, bold=True, cjk=cjk), fill=INK)
    draw.text((48, 143), subtitle, font=font(19 if not cjk else 18, cjk=cjk), fill=MUTED)

    centers = [148, 394, 640, 886, 1132]
    node_y = 240
    draw.line((centers[0], node_y, centers[-1], node_y), fill="#C9D2E6", width=4)
    for index in range(4):
        mid = (centers[index] + centers[index + 1]) // 2
        draw.polygon([(mid - 7, node_y - 5), (mid + 3, node_y), (mid - 7, node_y + 5)], fill=TEAL)

    label_face = font(13, bold=True, cjk=cjk)
    heading_face = font(19 if not cjk else 21, bold=True, cjk=cjk)
    body_face = font(15 if not cjk else 17, cjk=cjk)
    for index, ((label, heading, body), center) in enumerate(zip(steps, centers)):
        radius = 22
        draw.ellipse((center - radius, node_y - radius, center + radius, node_y + radius),
                     fill=INDIGO if index < 4 else TEAL, outline=WHITE, width=4)
        number = str(index + 1)
        box = draw.textbbox((0, 0), number, font=font(17, bold=True))
        draw.text((center - (box[2] - box[0]) / 2,
                   node_y - (box[3] - box[1]) / 2 - 2), number,
                  font=font(17, bold=True), fill=WHITE)
        left = center - 106
        draw.text((left, 286), label, font=label_face, fill=TEAL)
        lines = wrap_text(draw, heading, heading_face, 212)
        draw.multiline_text((left, 315), "\n".join(lines), font=heading_face,
                            fill=INK, spacing=3)
        body_y = 363 + max(0, len(lines) - 1) * 26
        draw_wrapped(draw, (left, body_y), body, body_face, 212, MUTED, spacing=5)
        if index < 4:
            draw.line((center + 106, 286, center + 106, 444), fill="#DCE2EF", width=1)

    draw.rounded_rectangle((48, 500, 1232, 604), radius=18, fill=INDIGO_DARK)
    draw.rounded_rectangle((72, 523, 82, 553), radius=5, fill=TEAL)
    draw.text((99, 519), boundary_label, font=font(15, bold=True, cjk=cjk), fill="#72E5CC")
    draw_wrapped(draw, (290, 516), boundary_copy,
                 font(17 if not cjk else 18, bold=True, cjk=cjk), 900, WHITE, spacing=4)
    draw.text((290, 571), boundary_note, font=font(14 if not cjk else 15, cjk=cjk), fill="#B8C1D8")
    return canvas


def draw_social_card() -> Image.Image:
    background = ImageOps.fit(Image.open(SOURCE_ART).convert("RGB"), (1280, 640),
                              method=Image.Resampling.LANCZOS, centering=(0.5, 0.5)).convert("RGBA")
    gradient = Image.new("RGBA", background.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gradient)
    start_x = 650
    for x in range(start_x, background.width):
        amount = (x - start_x) / (background.width - start_x)
        alpha = int(78 + 152 * amount)
        gd.line((x, 0, x, background.height), fill=(9, 13, 32, alpha))
    background = Image.alpha_composite(background, gradient)
    draw = ImageDraw.Draw(background)

    draw.rounded_rectangle((835, 76, 1157, 116), radius=20, fill="#00A98D")
    draw.text((856, 85), "OPEN SOURCE  ·  APACHE-2.0",
              font=font(16, bold=True), fill="#F7FFFD")

    logo = Image.open(DARK_LOGO).convert("RGBA")
    logo.thumbnail((70, 70), Image.Resampling.LANCZOS)
    background.alpha_composite(logo, (835, 151))
    draw = ImageDraw.Draw(background)
    draw.text((921, 148), "UPAW", font=font(78, bold=True), fill=WHITE)
    draw_wrapped(draw, (837, 247), "Universal Persistent Agent Workflow",
                 font(28, bold=True), 385, WHITE, spacing=5)
    draw.rounded_rectangle((837, 339, 925, 346), radius=4, fill=TEAL)
    draw_wrapped(draw, (837, 370),
                 "Plan proportionately. Act within host authority. Verify outcomes. Continue safely.",
                 font(21), 385, "#D8DDF0", spacing=6)
    draw.text((837, 570), "github.com/Misty4119/upaw", font=font(17, bold=True), fill="#72E5CC")
    return background.convert("RGB")


VIDEO_STAGES = [
    ("01 / ORIENT", "A clear path\nthrough agent work.",
     "One workflow, scaled to the task."),
    ("02 / ADAPT", "Match effort\nto uncertainty.",
     "Simple work stays direct. Risk gets structure."),
    ("03 / ACT", "Keep authority\nwith the host.",
     "The host supplies tools, identity, and permissions."),
    ("04 / VERIFY", "Check what\nactually changed.",
     "Use evidence. State what remains uncertain."),
    ("05 / CONTINUE", "Leave a safe\nnext step.",
     "Stop, hand off, or resume with UPAW."),
]


def render_video_frame(source: Image.Image, seconds: float) -> Image.Image:
    progress = min(max(seconds / VIDEO_SECONDS, 0.0), 1.0)
    zoom = 1.015 + progress * 0.018
    scaled_size = (int(VIDEO_WIDTH * zoom), int(VIDEO_HEIGHT * zoom))
    scaled = ImageOps.fit(source, scaled_size, method=Image.Resampling.LANCZOS,
                          centering=(0.40, 0.5))
    drift_x = int(math.sin(progress * math.tau) * 5)
    left = max(0, (scaled.width - VIDEO_WIDTH) // 2 + drift_x)
    top = max(0, (scaled.height - VIDEO_HEIGHT) // 2)
    frame = scaled.crop((left, top, left + VIDEO_WIDTH, top + VIDEO_HEIGHT)).convert("RGBA")

    gradient = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gradient)
    for x in range(530, VIDEO_WIDTH):
        amount = (x - 530) / (VIDEO_WIDTH - 530)
        alpha = int(46 + 158 * amount)
        gd.line((x, 0, x, VIDEO_HEIGHT), fill=(8, 12, 30, alpha))
    frame = Image.alpha_composite(frame, gradient)

    scene_index = min(int(seconds // 3), 4)
    scene_local = seconds - scene_index * 3
    opacity = min(1.0, scene_local / 0.22, (3 - scene_local) / 0.18)
    opacity = max(0.0, opacity)
    alpha = int(255 * opacity)
    overlay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    label, title, subtitle = VIDEO_STAGES[scene_index]
    draw.rounded_rectangle((690, 100, 706, 116), radius=7, fill=(*ImageColor(TEAL), alpha))
    draw.text((724, 96), label, font=font(18, bold=True), fill=(117, 234, 210, alpha))
    draw.multiline_text((690, 166), title, font=font(58, bold=True), fill=(*WHITE_COLOR(), alpha),
                        spacing=2, align="left")
    draw_wrapped_alpha(draw, (693, 330), subtitle, font(24), 495,
                       (220, 226, 242, alpha), spacing=6)

    draw.text((48, 644), "UPAW  ·  OPEN-SOURCE WORKFLOW", font=font(16, bold=True),
              fill=(225, 232, 248, int(220 * opacity)))
    # The five-step route is both a progress indicator and a compact legend.
    x0, x1, line_y = 700, 1215, 592
    step_xs = [x0 + i * (x1 - x0) / 4 for i in range(5)]
    draw.line((x0, line_y, x1, line_y), fill=(196, 207, 228, int(100 * opacity)), width=2)
    for i, x in enumerate(step_xs):
        active = i == scene_index
        color = ImageColor(TEAL) if active else (218, 225, 240)
        r = 8 if active else 5
        draw.ellipse((int(x - r), line_y - r, int(x + r), line_y + r), fill=(*color[:3], alpha))
        stage_name = ["Orient", "Adapt", "Act", "Verify", "Continue"][i]
        label_alpha = alpha if active else int(160 * opacity)
        box = draw.textbbox((0, 0), stage_name, font=font(13, bold=active))
        draw.text((x - (box[2] - box[0]) / 2, 611), stage_name,
                  font=font(13, bold=active), fill=(237, 241, 250, label_alpha))

    if scene_index == 4 and scene_local > 2.25:
        draw.rounded_rectangle((690, 414, 1048, 463), radius=24,
                               fill=(0, 169, 141, alpha))
        draw.text((716, 426), "misty4119.github.io/upaw",
                  font=font(17, bold=True), fill=(255, 255, 255, alpha))
    frame = Image.alpha_composite(frame, overlay)
    return frame.convert("RGB")


def ImageColor(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[index:index + 2], 16) for index in (0, 2, 4))


def WHITE_COLOR() -> tuple[int, int, int]:
    return ImageColor(WHITE)


def draw_wrapped_alpha(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str,
                       face: ImageFont.FreeTypeFont, width: int,
                       fill: tuple[int, int, int, int], *, spacing: int) -> None:
    rows = wrap_text(draw, text, face, width)
    draw.multiline_text(xy, "\n".join(rows), font=face, fill=fill,
                        spacing=spacing, align="left")


def write_subtitles() -> None:
    en = [
        "A clear path through agent work.",
        "Match effort to uncertainty.",
        "The host keeps authority.",
        "Verify what changed with evidence.",
        "Leave a clear next step.",
    ]
    zh = [
        "為 Agent 工作建立清晰路徑。",
        "依不確定性調整工作投入。",
        "宿主平台保有實際控制權。",
        "用證據驗證實際變化。",
        "留下清楚的下一步。",
    ]

    def timestamp(seconds: int) -> str:
        return f"00:00:{seconds:02d}.000"

    for name, rows in (("upaw-overview.en.vtt", en), ("upaw-overview.zh-TW.vtt", zh)):
        lines = ["WEBVTT", ""]
        for index, row in enumerate(rows):
            lines.extend((f"{timestamp(index * 3)} --> {timestamp((index + 1) * 3)}", row, ""))
        (ASSETS / name).write_text("\n".join(lines), encoding="utf-8", newline="\n")


def render_video() -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("FFmpeg is required to render the 15-second MP4.")
    source = Image.open(SOURCE_ART).convert("RGB")
    poster = render_video_frame(source, 0.3)
    save_png(poster, ASSETS / "upaw-overview-poster.png",
             title="UPAW 15-second workflow overview poster",
             description="A silent illustrated overview of UPAW's five-step workflow.")

    target = ASSETS / "upaw-overview-15s.mp4"
    command = [
        ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{VIDEO_WIDTH}x{VIDEO_HEIGHT}", "-r", str(VIDEO_FPS), "-i", "pipe:0",
        "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", str(VIDEO_SECONDS),
        "-metadata", "title=UPAW 15-second workflow overview",
        "-metadata", "comment=Silent illustrated workflow overview; not a live product recording",
        str(target),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    assert process.stdin is not None
    try:
        frame_count = VIDEO_FPS * VIDEO_SECONDS
        for frame_number in range(frame_count):
            seconds = frame_number / VIDEO_FPS
            process.stdin.write(render_video_frame(source, seconds).tobytes())
        process.stdin.close()
    except BaseException:
        process.kill()
        process.wait()
        raise
    result = process.wait()
    if result:
        raise SystemExit(f"FFmpeg failed with exit code {result}.")


def main() -> None:
    if not SOURCE_ART.is_file() or not LIGHT_LOGO.is_file() or not DARK_LOGO.is_file():
        raise SystemExit("Expected the source artwork and both existing UPAW logos.")
    ASSETS.mkdir(parents=True, exist_ok=True)
    save_png(draw_social_card(), ASSETS / "upaw-social-card.png",
             title="UPAW GitHub and Open Graph preview",
             description="Universal Persistent Agent Workflow. Plan proportionately, act within host authority, verify outcomes, continue safely.")
    save_png(draw_workflow_diagram(traditional_chinese=False), ASSETS / "upaw-workflow-diagram.png",
             title="UPAW workflow diagram",
             description="Five workflow checkpoints: orient, adapt effort, act within host authority, verify, and continue.")
    save_png(draw_workflow_diagram(traditional_chinese=True), ASSETS / "upaw-workflow-diagram.zh-TW.png",
             title="UPAW 工作流程圖",
             description="五個工作流程檢查點：確認目標、調整投入、依授權行動、驗證結果、安全延續。")
    write_subtitles()
    render_video()


if __name__ == "__main__":
    main()
